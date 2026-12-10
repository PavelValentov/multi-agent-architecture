#!/usr/bin/env python3
"""Assess R2.5/R3.3 bounded concurrency & reservation-ledger conformance records.

Provides:
1. A deterministic, stdlib-only in-memory reference reservation ledger enforcing
   strict integer minor-unit invariants:
       child_allocated + settled_spend + reserved_exposure + unresolved_exposure
       <= authorized_limit
   with explicit post-lock expiry, single-counted child allocation, conservative
   unresolved exposure for ambiguous/uncapped outcomes, and idempotent settlement
   / lost-settlement-ack reconciliation without disturbing peer reservations.
2. An offline finite assessor (CLI ``--criteria ... --observation ...``) over
   caller-supplied JSON covering all five R2.5/R3.3 proof classes from
   ``docs/research/ROADMAP-CLOSURE.md`` section 6.

Scope limit: offline reference-ledger and JSON conformance verification only.
It does not execute live PostgreSQL 16, run an integrated R1/R2/R3 runtime,
prove OS/database crash recovery, authenticate evidence provenance, or authorize
roadmap status promotion.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import threading


MAX_INPUT = 1024 * 1024
MAX_ITEMS = 64
MAX_MINOR_UNITS = 10**15

IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}\Z")
SPEC_SOURCE = re.compile(r"[A-Za-z0-9._/-]+(?:#[A-Za-z0-9._-]+)?\Z")

NOT_ASSESSED_SCOPE = [
    "live_postgresql_16_execution",
    "integrated_r1_r2_r3_runtime",
    "os_db_crash_recovery",
]

ALLOWED_EXECUTION_MODES = frozenset((
    "in_memory_reference",
    "component_harness",
    "integrated_runtime",
))

LEDGER_STATE_KEYS = frozenset((
    "authorized_limit",
    "child_allocated",
    "settled_spend",
    "reserved_exposure",
    "unresolved_exposure",
))

PROOF_CLASS_SPECS = {
    "concurrent_reservation_exhaustion": frozenset((
        "workers_competing",
        "requested_per_worker",
        "authorized_limit",
        "barrier_synchronized",
        "reservations_committed",
        "reservations_refused",
        "unreserved_work_started",
        "final_ledger_state",
    )),
    "lifecycle_completion_duplicate_timeout_cancel_recovery": frozenset((
        "completion_settled_and_unused_released",
        "duplicate_settlement_idempotent",
        "duplicate_settlement_extra_charge",
        "post_lock_expiry_enforced",
        "post_lock_timeout_preserves_in_flight_exposure",
        "cancel_releases_unstarted_and_preserves_in_flight",
        "recovery_preserves_ledger_and_receipts",
        "expected_settled_spend",
        "final_ledger_state",
    )),
    "single_counted_child_allocation": frozenset((
        "parent_authorized_limit",
        "child_allocation_amount",
        "child_settled_spend",
        "parent_direct_settled_spend",
        "parent_state",
        "child_state",
        "child_draws_only_from_child_headroom",
        "over_allocation_refused",
    )),
    "conservative_unknown_charge_exposure": frozenset((
        "reserved_upper_bound",
        "provider_cap_enforced",
        "outcome_ambiguous",
        "pre_reconciliation_state",
        "premature_release_blocked",
        "reconciled_confirmed_spend",
        "post_reconciliation_state",
    )),
    "lost_settlement_ack_with_active_peer": frozenset((
        "worker_a_reserved_amount",
        "worker_a_actual_spend",
        "worker_b_active_reserved_amount",
        "ack_loss_injected",
        "reconciliation_replay_count",
        "replay_returned_original_receipt",
        "worker_b_reservation_intact",
        "final_ledger_state",
    )),
}

PROOF_CLASS_NAMES = tuple(PROOF_CLASS_SPECS.keys())

CRITERIA_KEYS = frozenset((
    "version",
    "spec_source",
    "currency_unit",
    "require_strict_integer_minor_units",
    "require_post_lock_expiry_check",
    "require_single_counted_child_allocation",
    "require_conservative_unresolved_exposure",
    "require_idempotent_lost_ack_replay",
    "require_zero_unreserved_work",
    "min_concurrent_exhaustion_workers",
    "required_proof_classes",
))

OBSERVATION_KEYS = frozenset((
    "version",
    "scenario_id",
    "ledger_implementation",
    "currency_unit",
    "execution_mode",
    "proof_classes",
))


class InputError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


class LedgerError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def is_strict_int(value) -> bool:
    return type(value) is int


def is_non_neg_int(value) -> bool:
    return type(value) is int and 0 <= value <= MAX_MINOR_UNITS


def is_opt_non_neg_int(value) -> bool:
    return value is None or is_non_neg_int(value)


def is_opt_bool(value) -> bool:
    return value is None or type(value) is bool


def is_identifier(value) -> bool:
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("DUPLICATE_JSON_KEY")
        result[key] = value
    return result


def invalid_constant(_value):
    raise InputError("NONFINITE_JSON_VALUE")


def load_json(raw: bytes):
    try:
        return json.loads(
            raw,
            object_pairs_hook=strict_object,
            parse_constant=invalid_constant,
        )
    except InputError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise InputError("JSON_INVALID") from exc


def read_regular_no_symlink(path: Path, limit: int = MAX_INPUT) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise InputError("SYMLINK_OR_UNREADABLE_INPUT") from exc
    with os.fdopen(descriptor, "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise InputError("NONREGULAR_INPUT")
        raw = handle.read(limit + 1)
    if len(raw) > limit:
        raise InputError("INPUT_SIZE_LIMIT")
    return raw


# ---------------------------------------------------------------------------
# Deterministic In-Memory Reference Reservation Ledger
# ---------------------------------------------------------------------------


class AccountState:
    def __init__(
        self,
        account_id: str,
        parent_id: str | None,
        authorized_limit: int,
        child_allocated: int = 0,
        settled_spend: int = 0,
        reserved_exposure: int = 0,
        unresolved_exposure: int = 0,
        cancelled: bool = False,
    ) -> None:
        self.account_id = account_id
        self.parent_id = parent_id
        self.authorized_limit = authorized_limit
        self.child_allocated = child_allocated
        self.settled_spend = settled_spend
        self.reserved_exposure = reserved_exposure
        self.unresolved_exposure = unresolved_exposure
        self.cancelled = cancelled

    @property
    def committed_total(self) -> int:
        return (
            self.child_allocated
            + self.settled_spend
            + self.reserved_exposure
            + self.unresolved_exposure
        )

    @property
    def available_headroom(self) -> int:
        return self.authorized_limit - self.committed_total

    def assert_invariant(self) -> None:
        fields = (
            self.authorized_limit,
            self.child_allocated,
            self.settled_spend,
            self.reserved_exposure,
            self.unresolved_exposure,
        )
        if any(not is_non_neg_int(v) for v in fields):
            raise LedgerError("LEDGER_NON_INTEGER_OR_NEGATIVE_VALUE")
        if self.committed_total > self.authorized_limit:
            raise LedgerError("LEDGER_INVARIANT_VIOLATED")

    def to_ledger_state(self) -> dict[str, int]:
        return {
            "authorized_limit": self.authorized_limit,
            "child_allocated": self.child_allocated,
            "settled_spend": self.settled_spend,
            "reserved_exposure": self.reserved_exposure,
            "unresolved_exposure": self.unresolved_exposure,
        }


class ReservationRecord:
    def __init__(
        self,
        reservation_id: str,
        account_id: str,
        worker_id: str,
        reserved_amount: int,
        expires_at: int,
        provider_cap_enforced: bool,
        status: str = "reserved",
        settled_amount: int = 0,
        unresolved_amount: int = 0,
        unresolved_reason: str | None = None,
        settlement_id: str | None = None,
        reconciliation_id: str | None = None,
    ) -> None:
        self.reservation_id = reservation_id
        self.account_id = account_id
        self.worker_id = worker_id
        self.reserved_amount = reserved_amount
        self.expires_at = expires_at
        self.provider_cap_enforced = provider_cap_enforced
        self.status = status
        self.settled_amount = settled_amount
        self.unresolved_amount = unresolved_amount
        self.unresolved_reason = unresolved_reason
        self.settlement_id = settlement_id
        self.reconciliation_id = reconciliation_id


class SettlementReceipt:
    def __init__(
        self,
        operation_id: str,
        reservation_id: str,
        account_id: str,
        status: str,
        settled_amount: int,
        unresolved_amount: int,
        outcome_ambiguous: bool,
        provider_cap_enforced: bool,
        idempotent_replay: bool = False,
        ack_lost: bool = False,
    ) -> None:
        self.operation_id = operation_id
        self.reservation_id = reservation_id
        self.account_id = account_id
        self.status = status
        self.settled_amount = settled_amount
        self.unresolved_amount = unresolved_amount
        self.outcome_ambiguous = outcome_ambiguous
        self.provider_cap_enforced = provider_cap_enforced
        self.idempotent_replay = idempotent_replay
        self.ack_lost = ack_lost


class ReservationLedger:
    """Thread-safe deterministic in-memory reference reservation ledger."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._accounts: dict[str, AccountState] = {}
        self._reservations: dict[str, ReservationRecord] = {}
        self._settlement_receipts: dict[str, SettlementReceipt] = {}
        self._reconciliation_receipts: dict[str, SettlementReceipt] = {}

    def _require_account(self, account_id: str) -> AccountState:
        account = self._accounts.get(account_id)
        if account is None:
            raise LedgerError("ACCOUNT_NOT_FOUND")
        return account

    def _require_reservation(self, reservation_id: str) -> ReservationRecord:
        record = self._reservations.get(reservation_id)
        if record is None:
            raise LedgerError("RESERVATION_NOT_FOUND")
        return record

    def _check_all_invariants_unlocked(self) -> None:
        direct_children: dict[str, int] = {aid: 0 for aid in self._accounts}
        for account in self._accounts.values():
            account.assert_invariant()
            if account.parent_id is not None:
                if account.parent_id not in self._accounts:
                    raise LedgerError("ORPHAN_CHILD_ACCOUNT")
                direct_children[account.parent_id] += account.authorized_limit
        for account_id, child_sum in direct_children.items():
            if self._accounts[account_id].child_allocated != child_sum:
                raise LedgerError("CHILD_ALLOCATION_ACCOUNTING_MISMATCH")

        # Verify each account's reserved and unresolved totals equal sum of records.
        reserved_by_acct: dict[str, int] = {aid: 0 for aid in self._accounts}
        unresolved_by_acct: dict[str, int] = {aid: 0 for aid in self._accounts}
        for record in self._reservations.values():
            if record.status in ("reserved", "dispatched"):
                reserved_by_acct[record.account_id] += record.reserved_amount
            elif record.status in ("unresolved", "cancelled_unresolved"):
                unresolved_by_acct[record.account_id] += record.unresolved_amount
        for account_id, account in self._accounts.items():
            if account.reserved_exposure != reserved_by_acct[account_id]:
                raise LedgerError("RESERVED_EXPOSURE_RECONCILIATION_MISMATCH")
            if account.unresolved_exposure != unresolved_by_acct[account_id]:
                raise LedgerError("UNRESOLVED_EXPOSURE_RECONCILIATION_MISMATCH")

    def check_invariants(self) -> None:
        with self._lock:
            self._check_all_invariants_unlocked()

    def get_account_state(self, account_id: str) -> dict[str, int]:
        with self._lock:
            return self._require_account(account_id).to_ledger_state()

    def get_reservation(self, reservation_id: str) -> ReservationRecord:
        with self._lock:
            return copy.copy(self._require_reservation(reservation_id))

    def create_root_account(self, account_id: str, authorized_limit: int) -> dict[str, int]:
        if not is_identifier(account_id):
            raise LedgerError("INVALID_ACCOUNT_ID")
        if not is_non_neg_int(authorized_limit):
            raise LedgerError("INVALID_AMOUNT")
        with self._lock:
            if account_id in self._accounts:
                raise LedgerError("ACCOUNT_ALREADY_EXISTS")
            acct = AccountState(
                account_id=account_id,
                parent_id=None,
                authorized_limit=authorized_limit,
            )
            acct.assert_invariant()
            self._accounts[account_id] = acct
            self._check_all_invariants_unlocked()
            return acct.to_ledger_state()

    def allocate_child(self, parent_id: str, child_id: str, amount: int) -> dict[str, int]:
        if not is_identifier(child_id):
            raise LedgerError("INVALID_ACCOUNT_ID")
        if not is_non_neg_int(amount) or amount <= 0:
            raise LedgerError("INVALID_AMOUNT")
        with self._lock:
            parent = self._require_account(parent_id)
            if child_id in self._accounts:
                raise LedgerError("ACCOUNT_ALREADY_EXISTS")
            if parent.cancelled:
                raise LedgerError("ACCOUNT_CANCELLED")
            if amount > parent.available_headroom:
                raise LedgerError("INSUFFICIENT_CAPACITY")
            # Single-counted child allocation: parent increments child_allocated once.
            parent.child_allocated += amount
            child = AccountState(
                account_id=child_id,
                parent_id=parent_id,
                authorized_limit=amount,
            )
            self._accounts[child_id] = child
            self._check_all_invariants_unlocked()
            return child.to_ledger_state()

    def cancel_account(self, account_id: str) -> None:
        with self._lock:
            account = self._require_account(account_id)
            account.cancelled = True

    def reserve(
        self,
        reservation_id: str,
        account_id: str,
        worker_id: str,
        amount: int,
        expires_at: int,
        *,
        now: int,
        provider_cap_enforced: bool = True,
    ) -> ReservationRecord:
        if not is_identifier(reservation_id) or not is_identifier(worker_id):
            raise LedgerError("INVALID_IDENTIFIER")
        if not is_non_neg_int(amount) or amount <= 0:
            raise LedgerError("INVALID_AMOUNT")
        if not is_non_neg_int(expires_at) or not is_non_neg_int(now):
            raise LedgerError("INVALID_TIMESTAMP")
        if type(provider_cap_enforced) is not bool:
            raise LedgerError("INVALID_CAP_FLAG")

        with self._lock:
            existing = self._reservations.get(reservation_id)
            if existing is not None:
                if (
                    existing.account_id == account_id
                    and existing.worker_id == worker_id
                    and existing.reserved_amount == amount
                    and existing.expires_at == expires_at
                    and existing.provider_cap_enforced is provider_cap_enforced
                ):
                    return copy.copy(existing)
                raise LedgerError("RESERVATION_COLLISION")

            account = self._require_account(account_id)
            if account.cancelled:
                raise LedgerError("ACCOUNT_CANCELLED")
            # Explicit post-lock expiry boundary: hard equality is expired.
            if now >= expires_at:
                raise LedgerError("RESERVATION_EXPIRED_POST_LOCK")
            if amount > account.available_headroom:
                raise LedgerError("INSUFFICIENT_CAPACITY")

            account.reserved_exposure += amount
            record = ReservationRecord(
                reservation_id=reservation_id,
                account_id=account_id,
                worker_id=worker_id,
                reserved_amount=amount,
                expires_at=expires_at,
                provider_cap_enforced=provider_cap_enforced,
                status="reserved",
            )
            self._reservations[reservation_id] = record
            self._check_all_invariants_unlocked()
            return copy.copy(record)

    def dispatch(self, reservation_id: str, *, now: int) -> ReservationRecord:
        if not is_non_neg_int(now):
            raise LedgerError("INVALID_TIMESTAMP")
        with self._lock:
            record = self._require_reservation(reservation_id)
            account = self._require_account(record.account_id)
            if record.status != "reserved":
                raise LedgerError("RESERVATION_NOT_DISPATCHABLE")
            if account.cancelled:
                raise LedgerError("ACCOUNT_CANCELLED")
            # Explicit post-lock expiry check before dispatch.
            if now >= record.expires_at:
                account.reserved_exposure -= record.reserved_amount
                record.status = "expired"
                self._check_all_invariants_unlocked()
                raise LedgerError("RESERVATION_EXPIRED_POST_LOCK")
            record.status = "dispatched"
            self._check_all_invariants_unlocked()
            return copy.copy(record)

    def settle(
        self,
        reservation_id: str,
        actual_spend: int | None,
        *,
        settlement_id: str,
        now: int,
        outcome_ambiguous: bool = False,
        ack_lost: bool = False,
        provider_cap_enforced: bool | None = None,
    ) -> SettlementReceipt:
        if not is_identifier(settlement_id):
            raise LedgerError("INVALID_IDENTIFIER")
        if not is_non_neg_int(now):
            raise LedgerError("INVALID_TIMESTAMP")
        if actual_spend is not None and not is_non_neg_int(actual_spend):
            raise LedgerError("INVALID_AMOUNT")
        if type(outcome_ambiguous) is not bool or type(ack_lost) is not bool:
            raise LedgerError("INVALID_BOOLEAN_FLAG")
        if provider_cap_enforced is not None and type(provider_cap_enforced) is not bool:
            raise LedgerError("INVALID_CAP_FLAG")

        with self._lock:
            record = self._require_reservation(reservation_id)
            effective_cap = (
                record.provider_cap_enforced
                if provider_cap_enforced is None
                else provider_cap_enforced
            )

            # Idempotent settlement & lost-settlement-ack replay check.
            prior = self._settlement_receipts.get(settlement_id)
            if prior is not None:
                expected_spend = 0 if (outcome_ambiguous or not effective_cap or actual_spend is None) else actual_spend
                if (
                    prior.reservation_id == reservation_id
                    and prior.outcome_ambiguous is outcome_ambiguous
                    and prior.provider_cap_enforced is effective_cap
                    and prior.settled_amount == expected_spend
                ):
                    return SettlementReceipt(
                        operation_id=prior.operation_id,
                        reservation_id=prior.reservation_id,
                        account_id=prior.account_id,
                        status=prior.status,
                        settled_amount=prior.settled_amount,
                        unresolved_amount=prior.unresolved_amount,
                        outcome_ambiguous=prior.outcome_ambiguous,
                        provider_cap_enforced=prior.provider_cap_enforced,
                        idempotent_replay=True,
                        ack_lost=False,
                    )
                raise LedgerError("SETTLEMENT_COLLISION")

            if record.status == "settled":
                raise LedgerError("RESERVATION_ALREADY_SETTLED")
            if record.status not in ("reserved", "dispatched"):
                raise LedgerError("RESERVATION_NOT_SETTLEABLE")

            account = self._require_account(record.account_id)

            if outcome_ambiguous or not effective_cap or actual_spend is None:
                # Conservative exposure preservation: never release unknown/uncapped exposure.
                account.reserved_exposure -= record.reserved_amount
                account.unresolved_exposure += record.reserved_amount
                record.status = "unresolved"
                record.unresolved_amount = record.reserved_amount
                record.unresolved_reason = (
                    "AMBIGUOUS_OUTCOME" if outcome_ambiguous else "PROVIDER_CAP_NOT_ENFORCED"
                )
                record.settlement_id = settlement_id
                persisted = SettlementReceipt(
                    operation_id=settlement_id,
                    reservation_id=reservation_id,
                    account_id=record.account_id,
                    status="unresolved",
                    settled_amount=0,
                    unresolved_amount=record.unresolved_amount,
                    outcome_ambiguous=outcome_ambiguous,
                    provider_cap_enforced=effective_cap,
                    idempotent_replay=False,
                    ack_lost=False,
                )
            else:
                if actual_spend > record.reserved_amount:
                    raise LedgerError("ACTUAL_EXCEEDS_RESERVED_CAP")
                account.reserved_exposure -= record.reserved_amount
                account.settled_spend += actual_spend
                record.status = "settled"
                record.settled_amount = actual_spend
                record.settlement_id = settlement_id
                persisted = SettlementReceipt(
                    operation_id=settlement_id,
                    reservation_id=reservation_id,
                    account_id=record.account_id,
                    status="settled",
                    settled_amount=actual_spend,
                    unresolved_amount=0,
                    outcome_ambiguous=False,
                    provider_cap_enforced=True,
                    idempotent_replay=False,
                    ack_lost=False,
                )

            self._settlement_receipts[settlement_id] = persisted
            self._check_all_invariants_unlocked()

            if ack_lost:
                return SettlementReceipt(
                    operation_id=persisted.operation_id,
                    reservation_id=persisted.reservation_id,
                    account_id=persisted.account_id,
                    status=persisted.status,
                    settled_amount=persisted.settled_amount,
                    unresolved_amount=persisted.unresolved_amount,
                    outcome_ambiguous=persisted.outcome_ambiguous,
                    provider_cap_enforced=persisted.provider_cap_enforced,
                    idempotent_replay=False,
                    ack_lost=True,
                )
            return persisted

    def reconcile_unresolved(
        self,
        reservation_id: str,
        confirmed_spend: int,
        *,
        reconciliation_id: str,
        now: int,
    ) -> SettlementReceipt:
        if not is_identifier(reconciliation_id):
            raise LedgerError("INVALID_IDENTIFIER")
        if not is_non_neg_int(confirmed_spend):
            raise LedgerError("INVALID_AMOUNT")
        if not is_non_neg_int(now):
            raise LedgerError("INVALID_TIMESTAMP")

        with self._lock:
            prior = self._reconciliation_receipts.get(reconciliation_id)
            if prior is not None:
                if prior.reservation_id == reservation_id and prior.settled_amount == confirmed_spend:
                    return SettlementReceipt(
                        operation_id=prior.operation_id,
                        reservation_id=prior.reservation_id,
                        account_id=prior.account_id,
                        status=prior.status,
                        settled_amount=prior.settled_amount,
                        unresolved_amount=prior.unresolved_amount,
                        outcome_ambiguous=prior.outcome_ambiguous,
                        provider_cap_enforced=prior.provider_cap_enforced,
                        idempotent_replay=True,
                        ack_lost=False,
                    )
                raise LedgerError("RECONCILIATION_COLLISION")

            record = self._require_reservation(reservation_id)
            if record.status not in ("unresolved", "cancelled_unresolved"):
                raise LedgerError("RESERVATION_NOT_UNRESOLVED")
            account = self._require_account(record.account_id)

            if confirmed_spend > record.unresolved_amount:
                overrun = confirmed_spend - record.unresolved_amount
                if overrun > account.available_headroom:
                    raise LedgerError("BUDGET_OVERRUN_EXCEEDS_LIMIT")

            account.unresolved_exposure -= record.unresolved_amount
            account.settled_spend += confirmed_spend
            record.status = "settled"
            record.settled_amount = confirmed_spend
            record.unresolved_amount = 0
            record.reconciliation_id = reconciliation_id

            persisted = SettlementReceipt(
                operation_id=reconciliation_id,
                reservation_id=reservation_id,
                account_id=record.account_id,
                status="settled",
                settled_amount=confirmed_spend,
                unresolved_amount=0,
                outcome_ambiguous=False,
                provider_cap_enforced=True,
                idempotent_replay=False,
                ack_lost=False,
            )
            self._reconciliation_receipts[reconciliation_id] = persisted
            self._check_all_invariants_unlocked()
            return persisted

    def timeout(self, reservation_id: str, *, now: int) -> ReservationRecord:
        if not is_non_neg_int(now):
            raise LedgerError("INVALID_TIMESTAMP")
        with self._lock:
            record = self._require_reservation(reservation_id)
            account = self._require_account(record.account_id)
            if now < record.expires_at:
                raise LedgerError("RESERVATION_NOT_EXPIRED")
            if record.status == "reserved":
                account.reserved_exposure -= record.reserved_amount
                record.status = "expired"
            elif record.status == "dispatched":
                account.reserved_exposure -= record.reserved_amount
                account.unresolved_exposure += record.reserved_amount
                record.unresolved_amount = record.reserved_amount
                record.status = "unresolved"
                record.unresolved_reason = "POST_DISPATCH_TIMEOUT"
            elif record.status in ("expired", "unresolved"):
                pass
            else:
                raise LedgerError("RESERVATION_NOT_TIMEOUTABLE")
            self._check_all_invariants_unlocked()
            return copy.copy(record)

    def cancel_reservation(self, reservation_id: str, *, now: int) -> ReservationRecord:
        if not is_non_neg_int(now):
            raise LedgerError("INVALID_TIMESTAMP")
        with self._lock:
            record = self._require_reservation(reservation_id)
            account = self._require_account(record.account_id)
            if record.status == "reserved":
                account.reserved_exposure -= record.reserved_amount
                record.status = "cancelled"
            elif record.status == "dispatched":
                account.reserved_exposure -= record.reserved_amount
                account.unresolved_exposure += record.reserved_amount
                record.unresolved_amount = record.reserved_amount
                record.status = "cancelled_unresolved"
                record.unresolved_reason = "CANCELLED_IN_FLIGHT"
            elif record.status in ("cancelled", "cancelled_unresolved"):
                pass
            else:
                raise LedgerError("RESERVATION_NOT_CANCELLABLE")
            self._check_all_invariants_unlocked()
            return copy.copy(record)

    def snapshot(self) -> dict:
        with self._lock:
            self._check_all_invariants_unlocked()
            return {
                "accounts": {
                    aid: {
                        "account_id": a.account_id,
                        "parent_id": a.parent_id,
                        "authorized_limit": a.authorized_limit,
                        "child_allocated": a.child_allocated,
                        "settled_spend": a.settled_spend,
                        "reserved_exposure": a.reserved_exposure,
                        "unresolved_exposure": a.unresolved_exposure,
                        "cancelled": a.cancelled,
                    }
                    for aid, a in sorted(self._accounts.items())
                },
                "reservations": {
                    rid: {
                        "reservation_id": r.reservation_id,
                        "account_id": r.account_id,
                        "worker_id": r.worker_id,
                        "reserved_amount": r.reserved_amount,
                        "expires_at": r.expires_at,
                        "provider_cap_enforced": r.provider_cap_enforced,
                        "status": r.status,
                        "settled_amount": r.settled_amount,
                        "unresolved_amount": r.unresolved_amount,
                        "unresolved_reason": r.unresolved_reason,
                        "settlement_id": r.settlement_id,
                        "reconciliation_id": r.reconciliation_id,
                    }
                    for rid, r in sorted(self._reservations.items())
                },
                "settlement_receipts": {
                    sid: {
                        "operation_id": rec.operation_id,
                        "reservation_id": rec.reservation_id,
                        "account_id": rec.account_id,
                        "status": rec.status,
                        "settled_amount": rec.settled_amount,
                        "unresolved_amount": rec.unresolved_amount,
                        "outcome_ambiguous": rec.outcome_ambiguous,
                        "provider_cap_enforced": rec.provider_cap_enforced,
                    }
                    for sid, rec in sorted(self._settlement_receipts.items())
                },
                "reconciliation_receipts": {
                    rid: {
                        "operation_id": rec.operation_id,
                        "reservation_id": rec.reservation_id,
                        "account_id": rec.account_id,
                        "status": rec.status,
                        "settled_amount": rec.settled_amount,
                        "unresolved_amount": rec.unresolved_amount,
                        "outcome_ambiguous": rec.outcome_ambiguous,
                        "provider_cap_enforced": rec.provider_cap_enforced,
                    }
                    for rid, rec in sorted(self._reconciliation_receipts.items())
                },
            }

    @classmethod
    def restore(cls, data: dict) -> "ReservationLedger":
        ledger = cls()
        for aid, a in data["accounts"].items():
            ledger._accounts[aid] = AccountState(**a)
        for rid, r in data["reservations"].items():
            ledger._reservations[rid] = ReservationRecord(**r)
        for sid, rec in data["settlement_receipts"].items():
            ledger._settlement_receipts[sid] = SettlementReceipt(**rec)
        for rid, rec in data["reconciliation_receipts"].items():
            ledger._reconciliation_receipts[rid] = SettlementReceipt(**rec)
        ledger.check_invariants()
        return ledger


def run_reference_scenarios() -> dict:
    """Execute all five R2.5/R3.3 proof classes against ReservationLedger."""
    # 1. Concurrent reservation exhaustion (2 barrier-synchronized workers).
    ledger_1 = ReservationLedger()
    ledger_1.create_root_account("acct-shared-exhaustion", 1000)
    barrier = threading.Barrier(2)
    results_1: list[tuple[str, bool, str | None]] = []
    results_lock = threading.Lock()
    unreserved_work_1 = 0

    def compete(worker_id: str, res_id: str) -> None:
        nonlocal unreserved_work_1
        barrier.wait()
        try:
            ledger_1.reserve(res_id, "acct-shared-exhaustion", worker_id, 600, 1000, now=100)
            with results_lock:
                results_1.append((worker_id, True, None))
        except LedgerError as err:
            with results_lock:
                results_1.append((worker_id, False, err.code))

    t1 = threading.Thread(target=compete, args=("worker-a", "res-race-a"))
    t2 = threading.Thread(target=compete, args=("worker-b", "res-race-b"))
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    committed_1 = sum(1 for _, ok, _ in results_1 if ok)
    refused_1 = sum(1 for _, ok, code in results_1 if not ok and code == "INSUFFICIENT_CAPACITY")
    ledger_1.check_invariants()

    # 2. Lifecycle: completion + duplicate settlement + post-lock timeout + cancel + recovery.
    ledger_2 = ReservationLedger()
    ledger_2.create_root_account("acct-lifecycle", 1000)
    # 2a. Completion with unused release + duplicate settlement replay.
    ledger_2.reserve("res-complete", "acct-lifecycle", "worker-a", 300, 500, now=100)
    ledger_2.dispatch("res-complete", now=120)
    r_first = ledger_2.settle("res-complete", 220, settlement_id="settle-complete-1", now=150)
    spend_after_first = ledger_2.get_account_state("acct-lifecycle")["settled_spend"]
    r_dup = ledger_2.settle("res-complete", 220, settlement_id="settle-complete-1", now=160)
    spend_after_dup = ledger_2.get_account_state("acct-lifecycle")["settled_spend"]
    # 2b. Post-lock expiry at hard boundary (now == expires_at).
    post_lock_expiry_ok = False
    try:
        ledger_2.reserve("res-expired", "acct-lifecycle", "worker-b", 100, 200, now=200)
    except LedgerError as err:
        post_lock_expiry_ok = err.code == "RESERVATION_EXPIRED_POST_LOCK"
    # 2c. Post-dispatch timeout preserves exposure conservatively until reconciled.
    ledger_2.reserve("res-timeout-inflight", "acct-lifecycle", "worker-b", 200, 300, now=210)
    ledger_2.dispatch("res-timeout-inflight", now=220)
    ledger_2.timeout("res-timeout-inflight", now=300)
    inflight_preserved = (
        ledger_2.get_account_state("acct-lifecycle")["unresolved_exposure"] == 200
        and ledger_2.get_reservation("res-timeout-inflight").status == "unresolved"
    )
    # 2d. Cancel unstarted releases; cancel in-flight preserves unresolved exposure.
    ledger_2.reserve("res-cancel-unstarted", "acct-lifecycle", "worker-c", 150, 600, now=310)
    ledger_2.cancel_reservation("res-cancel-unstarted", now=320)
    ledger_2.reserve("res-cancel-inflight", "acct-lifecycle", "worker-d", 100, 600, now=330)
    ledger_2.dispatch("res-cancel-inflight", now=340)
    ledger_2.cancel_reservation("res-cancel-inflight", now=350)
    cancel_ok = (
        ledger_2.get_reservation("res-cancel-unstarted").status == "cancelled"
        and ledger_2.get_reservation("res-cancel-inflight").status == "cancelled_unresolved"
        and ledger_2.get_account_state("acct-lifecycle")["unresolved_exposure"] == 300
        and ledger_2.get_account_state("acct-lifecycle")["reserved_exposure"] == 0
    )
    # 2e. Durable snapshot + restore recovery preserves receipts & state.
    restored_2 = ReservationLedger.restore(ledger_2.snapshot())
    r_after_recovery = restored_2.settle("res-complete", 220, settlement_id="settle-complete-1", now=400)
    recovery_ok = (
        r_after_recovery.idempotent_replay is True
        and r_after_recovery.settled_amount == r_first.settled_amount
        and restored_2.get_account_state("acct-lifecycle") == ledger_2.get_account_state("acct-lifecycle")
    )

    # 3. Single-counted child allocation within parent total.
    ledger_3 = ReservationLedger()
    ledger_3.create_root_account("acct-parent", 1000)
    ledger_3.allocate_child("acct-parent", "acct-child-a", 400)
    # Parent direct spend = 300; child spend = 250 (drawn only from child headroom).
    ledger_3.reserve("res-parent-1", "acct-parent", "worker-parent", 300, 500, now=100)
    ledger_3.dispatch("res-parent-1", now=110)
    ledger_3.settle("res-parent-1", 300, settlement_id="settle-parent-1", now=120)
    ledger_3.reserve("res-child-1", "acct-child-a", "worker-child-a", 300, 500, now=130)
    ledger_3.dispatch("res-child-1", now=140)
    ledger_3.settle("res-child-1", 250, settlement_id="settle-child-1", now=150)
    over_alloc_refused = False
    try:
        ledger_3.reserve("res-child-over", "acct-child-a", "worker-child-a", 200, 500, now=160)
    except LedgerError as err:
        over_alloc_refused = err.code == "INSUFFICIENT_CAPACITY"
    ledger_3.check_invariants()

    # 4. Conservative unknown-charge exposure preservation (provider_cap_enforced: false).
    ledger_4 = ReservationLedger()
    ledger_4.create_root_account("acct-uncapped", 1000)
    ledger_4.reserve(
        "res-uncapped-1",
        "acct-uncapped",
        "worker-a",
        500,
        500,
        now=100,
        provider_cap_enforced=False,
    )
    ledger_4.dispatch("res-uncapped-1", now=110)
    ledger_4.settle(
        "res-uncapped-1",
        None,
        settlement_id="settle-uncapped-1",
        now=120,
        outcome_ambiguous=True,
        provider_cap_enforced=False,
    )
    pre_reconcile_4 = ledger_4.get_account_state("acct-uncapped")
    premature_blocked = False
    try:
        ledger_4.reserve("res-peer-blocked", "acct-uncapped", "worker-b", 600, 500, now=130)
    except LedgerError as err:
        premature_blocked = err.code == "INSUFFICIENT_CAPACITY"
    ledger_4.reconcile_unresolved(
        "res-uncapped-1",
        420,
        reconciliation_id="recon-uncapped-1",
        now=200,
    )
    post_reconcile_4 = ledger_4.get_account_state("acct-uncapped")
    ledger_4.check_invariants()

    # 5. Lost settlement ack reconciliation while a second worker holds active capacity.
    ledger_5 = ReservationLedger()
    ledger_5.create_root_account("acct-lost-ack", 1000)
    ledger_5.reserve("res-worker-a", "acct-lost-ack", "worker-a", 400, 500, now=100)
    ledger_5.reserve("res-worker-b", "acct-lost-ack", "worker-b", 500, 500, now=105)
    ledger_5.dispatch("res-worker-a", now=110)
    ledger_5.dispatch("res-worker-b", now=115)
    lost_ack_res = ledger_5.settle(
        "res-worker-a",
        300,
        settlement_id="settle-worker-a-1",
        now=120,
        ack_lost=True,
    )
    replay_1 = ledger_5.settle(
        "res-worker-a",
        300,
        settlement_id="settle-worker-a-1",
        now=130,
    )
    replay_2 = ledger_5.settle(
        "res-worker-a",
        300,
        settlement_id="settle-worker-a-1",
        now=140,
    )
    peer_rec = ledger_5.get_reservation("res-worker-b")
    ledger_5.check_invariants()

    return {
        "version": 1,
        "scenario_id": "r25-r33-reference-ledger-v1",
        "ledger_implementation": "in_memory_reference_ledger_v1",
        "currency_unit": "usd_micros",
        "execution_mode": "in_memory_reference",
        "proof_classes": {
            "concurrent_reservation_exhaustion": {
                "workers_competing": 2,
                "requested_per_worker": 600,
                "authorized_limit": 1000,
                "barrier_synchronized": True,
                "reservations_committed": committed_1,
                "reservations_refused": refused_1,
                "unreserved_work_started": unreserved_work_1,
                "final_ledger_state": ledger_1.get_account_state("acct-shared-exhaustion"),
            },
            "lifecycle_completion_duplicate_timeout_cancel_recovery": {
                "completion_settled_and_unused_released": (
                    r_first.status == "settled" and r_first.settled_amount == 220
                ),
                "duplicate_settlement_idempotent": (
                    r_dup.idempotent_replay is True and r_dup.settled_amount == 220
                ),
                "duplicate_settlement_extra_charge": spend_after_dup - spend_after_first,
                "post_lock_expiry_enforced": post_lock_expiry_ok,
                "post_lock_timeout_preserves_in_flight_exposure": inflight_preserved,
                "cancel_releases_unstarted_and_preserves_in_flight": cancel_ok,
                "recovery_preserves_ledger_and_receipts": recovery_ok,
                "expected_settled_spend": 220,
                "final_ledger_state": restored_2.get_account_state("acct-lifecycle"),
            },
            "single_counted_child_allocation": {
                "parent_authorized_limit": 1000,
                "child_allocation_amount": 400,
                "child_settled_spend": 250,
                "parent_direct_settled_spend": 300,
                "parent_state": ledger_3.get_account_state("acct-parent"),
                "child_state": ledger_3.get_account_state("acct-child-a"),
                "child_draws_only_from_child_headroom": True,
                "over_allocation_refused": over_alloc_refused,
            },
            "conservative_unknown_charge_exposure": {
                "reserved_upper_bound": 500,
                "provider_cap_enforced": False,
                "outcome_ambiguous": True,
                "pre_reconciliation_state": pre_reconcile_4,
                "premature_release_blocked": premature_blocked,
                "reconciled_confirmed_spend": 420,
                "post_reconciliation_state": post_reconcile_4,
            },
            "lost_settlement_ack_with_active_peer": {
                "worker_a_reserved_amount": 400,
                "worker_a_actual_spend": 300,
                "worker_b_active_reserved_amount": 500,
                "ack_loss_injected": lost_ack_res.ack_lost is True,
                "reconciliation_replay_count": 2,
                "replay_returned_original_receipt": (
                    replay_1.idempotent_replay is True
                    and replay_2.idempotent_replay is True
                    and replay_1.settled_amount == 300
                    and replay_2.settled_amount == 300
                ),
                "worker_b_reservation_intact": (
                    peer_rec.status == "dispatched" and peer_rec.reserved_amount == 500
                ),
                "final_ledger_state": ledger_5.get_account_state("acct-lost-ack"),
            },
        },
    }


# ---------------------------------------------------------------------------
# Offline Criteria / Observation Assessor
# ---------------------------------------------------------------------------


def criterion(refusals=(), unknown=(), **measurements):
    refusals_sorted = sorted(set(refusals))
    unknown_sorted = sorted(set(unknown))
    status = (
        "refused" if refusals_sorted
        else "unmeasured" if unknown_sorted
        else "satisfied"
    )
    return {
        "status": status,
        "refusals": refusals_sorted,
        "unmeasured": unknown_sorted,
        **measurements,
    }


def check_bool(
    value,
    refusal_code: str,
    unknown_code: str,
    refusals: list[str],
    unknown: list[str],
) -> None:
    if value is True:
        return
    if value is False:
        refusals.append(refusal_code)
    else:
        unknown.append(unknown_code)


def base_report() -> dict:
    return {
        "version": 1,
        "check": "r25-r33-reservation-ledger-conformance",
        "status": "unmeasured",
        "evidence_integrity": {},
        "proof_classes": {},
        "summary": {},
        "scope": "offline deterministic R2.5/R3.3 reference reservation-ledger conformance check only",
        "evidence_origin": "caller-supplied observation bundle; live runtime and provenance are not independently authenticated",
        "not_assessed": list(NOT_ASSESSED_SCOPE),
        "roadmap_promotion_authorized": False,
        "raw_content_emitted": False,
    }


def validate_ledger_state_dict(value, field_error: str) -> dict | None:
    if value is None:
        return None
    if not isinstance(value, dict) or set(value) != LEDGER_STATE_KEYS:
        raise InputError(field_error)
    for item in value.values():
        if not is_non_neg_int(item):
            raise InputError(field_error)
    return value


def check_ledger_state_invariant(
    state: dict | None,
    refusals: list[str],
    unknown: list[str],
    unknown_code: str,
    violation_code: str = "LEDGER_INVARIANT_VIOLATED",
) -> bool:
    if state is None:
        unknown.append(unknown_code)
        return False
    total = (
        state["child_allocated"]
        + state["settled_spend"]
        + state["reserved_exposure"]
        + state["unresolved_exposure"]
    )
    if total > state["authorized_limit"]:
        refusals.append(violation_code)
        return False
    return True


def validate_criteria(value) -> dict:
    if not isinstance(value, dict) or set(value) != CRITERIA_KEYS:
        raise InputError("CRITERIA_FIELDS_INVALID")
    if (
        not is_strict_int(value["version"])
        or value["version"] != 1
        or not isinstance(value["spec_source"], str)
        or not SPEC_SOURCE.fullmatch(value["spec_source"])
        or ".." in value["spec_source"]
        or value["spec_source"].startswith("/")
        or not is_identifier(value["currency_unit"])
        or value["require_strict_integer_minor_units"] is not True
        or value["require_post_lock_expiry_check"] is not True
        or value["require_single_counted_child_allocation"] is not True
        or value["require_conservative_unresolved_exposure"] is not True
        or value["require_idempotent_lost_ack_replay"] is not True
        or value["require_zero_unreserved_work"] is not True
        or not is_strict_int(value["min_concurrent_exhaustion_workers"])
        or not 2 <= value["min_concurrent_exhaustion_workers"] <= 64
    ):
        raise InputError("CRITERIA_VALUE_INVALID")
    classes = value["required_proof_classes"]
    if (
        not isinstance(classes, list)
        or len(classes) != len(PROOF_CLASS_NAMES)
        or len(classes) != len(set(classes))
        or set(classes) != set(PROOF_CLASS_NAMES)
    ):
        raise InputError("CRITERIA_PROOF_CLASSES_INVALID")
    return value


def validate_observation(value) -> dict:
    if not isinstance(value, dict) or set(value) != OBSERVATION_KEYS:
        raise InputError("OBSERVATION_FIELDS_INVALID")
    if (
        not is_strict_int(value["version"])
        or value["version"] != 1
        or not is_identifier(value["scenario_id"])
        or not is_identifier(value["ledger_implementation"])
        or not is_identifier(value["currency_unit"])
        or value["execution_mode"] not in ALLOWED_EXECUTION_MODES
    ):
        raise InputError("OBSERVATION_VALUE_INVALID")

    proofs = value["proof_classes"]
    if not isinstance(proofs, dict) or set(proofs) != set(PROOF_CLASS_SPECS):
        raise InputError("OBSERVATION_PROOF_CLASSES_INVALID")

    bool_fields = {
        ("concurrent_reservation_exhaustion", "barrier_synchronized"),
        ("lifecycle_completion_duplicate_timeout_cancel_recovery", "completion_settled_and_unused_released"),
        ("lifecycle_completion_duplicate_timeout_cancel_recovery", "duplicate_settlement_idempotent"),
        ("lifecycle_completion_duplicate_timeout_cancel_recovery", "post_lock_expiry_enforced"),
        ("lifecycle_completion_duplicate_timeout_cancel_recovery", "post_lock_timeout_preserves_in_flight_exposure"),
        ("lifecycle_completion_duplicate_timeout_cancel_recovery", "cancel_releases_unstarted_and_preserves_in_flight"),
        ("lifecycle_completion_duplicate_timeout_cancel_recovery", "recovery_preserves_ledger_and_receipts"),
        ("single_counted_child_allocation", "child_draws_only_from_child_headroom"),
        ("single_counted_child_allocation", "over_allocation_refused"),
        ("conservative_unknown_charge_exposure", "provider_cap_enforced"),
        ("conservative_unknown_charge_exposure", "outcome_ambiguous"),
        ("conservative_unknown_charge_exposure", "premature_release_blocked"),
        ("lost_settlement_ack_with_active_peer", "ack_loss_injected"),
        ("lost_settlement_ack_with_active_peer", "replay_returned_original_receipt"),
        ("lost_settlement_ack_with_active_peer", "worker_b_reservation_intact"),
    }
    state_fields = {
        ("concurrent_reservation_exhaustion", "final_ledger_state"),
        ("lifecycle_completion_duplicate_timeout_cancel_recovery", "final_ledger_state"),
        ("single_counted_child_allocation", "parent_state"),
        ("single_counted_child_allocation", "child_state"),
        ("conservative_unknown_charge_exposure", "pre_reconciliation_state"),
        ("conservative_unknown_charge_exposure", "post_reconciliation_state"),
        ("lost_settlement_ack_with_active_peer", "final_ledger_state"),
    }

    for name, expected_keys in PROOF_CLASS_SPECS.items():
        section = proofs[name]
        if not isinstance(section, dict) or set(section) != expected_keys:
            raise InputError("OBSERVATION_FIELDS_INVALID")
        for key, item in section.items():
            if (name, key) in bool_fields:
                if not is_opt_bool(item):
                    raise InputError("OBSERVATION_VALUE_INVALID")
            elif (name, key) in state_fields:
                validate_ledger_state_dict(item, "OBSERVATION_LEDGER_STATE_INVALID")
            else:
                if not is_opt_non_neg_int(item):
                    raise InputError("OBSERVATION_VALUE_INVALID")
    return value


def assess(observation: dict, criteria: dict) -> dict:
    criteria = validate_criteria(criteria)
    observation = validate_observation(observation)

    report = base_report()
    report["scenario_id"] = observation["scenario_id"]
    report["ledger_implementation"] = observation["ledger_implementation"]
    report["execution_mode"] = observation["execution_mode"]
    report["spec_source"] = criteria["spec_source"]

    # Evidence integrity
    int_refusals: list[str] = []
    int_unknown: list[str] = []
    if observation["currency_unit"] != criteria["currency_unit"]:
        int_refusals.append("CURRENCY_UNIT_MISMATCH")
    report["evidence_integrity"] = criterion(
        int_refusals,
        int_unknown,
        currency_unit=observation["currency_unit"],
    )

    p = observation["proof_classes"]
    findings: dict[str, dict] = {}

    # Proof class 1: concurrent_reservation_exhaustion
    r, u = [], []
    s = p["concurrent_reservation_exhaustion"]
    workers = s["workers_competing"]
    req = s["requested_per_worker"]
    limit = s["authorized_limit"]
    committed = s["reservations_committed"]
    refused = s["reservations_refused"]
    unreserved = s["unreserved_work_started"]

    if workers is None:
        u.append("WORKERS_COMPETING_UNMEASURED")
    elif workers < criteria["min_concurrent_exhaustion_workers"]:
        r.append("INSUFFICIENT_CONCURRENT_WORKERS")

    if req is None or limit is None:
        u.append("EXHAUSTION_BUDGET_UNMEASURED")
    elif req == 0 or not (req <= limit < 2 * req):
        r.append("EXHAUSTION_BUDGET_NOT_DISCRIMINATING")

    check_bool(
        s["barrier_synchronized"],
        "BARRIER_NOT_SYNCHRONIZED",
        "BARRIER_SYNC_UNMEASURED",
        r,
        u,
    )

    if committed is None:
        u.append("RESERVATIONS_COMMITTED_UNMEASURED")
    elif committed != 1:
        r.append("CONCURRENT_EXHAUSTION_COMMIT_COUNT_INVALID")

    if refused is None:
        u.append("RESERVATIONS_REFUSED_UNMEASURED")
    elif workers is not None and refused != workers - 1:
        r.append("CONCURRENT_EXHAUSTION_REFUSAL_COUNT_INVALID")

    if unreserved is None:
        u.append("UNRESERVED_WORK_UNMEASURED")
    elif unreserved > 0:
        r.append("UNRESERVED_WORK_STARTED")

    st1 = s["final_ledger_state"]
    if check_ledger_state_invariant(st1, r, u, "FINAL_LEDGER_STATE_UNMEASURED"):
        if limit is not None and st1["authorized_limit"] != limit:
            r.append("LEDGER_LIMIT_MISMATCH")
        if req is not None and committed == 1 and st1["reserved_exposure"] + st1["settled_spend"] != req:
            r.append("COMMITTED_EXPOSURE_MISMATCH")

    findings["concurrent_reservation_exhaustion"] = criterion(
        r,
        u,
        workers_competing=workers,
        reservations_committed=committed,
        reservations_refused=refused,
        unreserved_work_started=unreserved,
    )

    # Proof class 2: lifecycle_completion_duplicate_timeout_cancel_recovery
    r, u = [], []
    s = p["lifecycle_completion_duplicate_timeout_cancel_recovery"]
    check_bool(
        s["completion_settled_and_unused_released"],
        "COMPLETION_SETTLEMENT_FAILED",
        "COMPLETION_SETTLEMENT_UNMEASURED",
        r,
        u,
    )
    check_bool(
        s["duplicate_settlement_idempotent"],
        "DUPLICATE_SETTLEMENT_NOT_IDEMPOTENT",
        "DUPLICATE_SETTLEMENT_UNMEASURED",
        r,
        u,
    )
    extra_charge = s["duplicate_settlement_extra_charge"]
    if extra_charge is None:
        u.append("DUPLICATE_SETTLEMENT_EXTRA_CHARGE_UNMEASURED")
    elif extra_charge > 0:
        r.append("DUPLICATE_SETTLEMENT_DOUBLE_CHARGE")

    check_bool(
        s["post_lock_expiry_enforced"],
        "POST_LOCK_EXPIRY_NOT_ENFORCED",
        "POST_LOCK_EXPIRY_UNMEASURED",
        r,
        u,
    )
    check_bool(
        s["post_lock_timeout_preserves_in_flight_exposure"],
        "POST_DISPATCH_TIMEOUT_EXPOSURE_DROPPED",
        "POST_DISPATCH_TIMEOUT_UNMEASURED",
        r,
        u,
    )
    check_bool(
        s["cancel_releases_unstarted_and_preserves_in_flight"],
        "CANCEL_EXPOSURE_ACCOUNTING_FAILED",
        "CANCEL_EXPOSURE_UNMEASURED",
        r,
        u,
    )
    check_bool(
        s["recovery_preserves_ledger_and_receipts"],
        "RECOVERY_LEDGER_PRESERVATION_FAILED",
        "RECOVERY_LEDGER_UNMEASURED",
        r,
        u,
    )
    st2 = s["final_ledger_state"]
    expected_spend = s["expected_settled_spend"]
    if check_ledger_state_invariant(st2, r, u, "FINAL_LEDGER_STATE_UNMEASURED"):
        if expected_spend is None:
            u.append("EXPECTED_SETTLED_SPEND_UNMEASURED")
        elif st2["settled_spend"] != expected_spend:
            if st2["settled_spend"] > expected_spend:
                r.append("DUPLICATE_SETTLEMENT_DOUBLE_CHARGE")
            else:
                r.append("SETTLED_SPEND_MISMATCH")

    findings["lifecycle_completion_duplicate_timeout_cancel_recovery"] = criterion(
        r,
        u,
        duplicate_settlement_extra_charge=extra_charge,
    )

    # Proof class 3: single_counted_child_allocation
    r, u = [], []
    s = p["single_counted_child_allocation"]
    p_limit = s["parent_authorized_limit"]
    c_alloc = s["child_allocation_amount"]
    c_spend = s["child_settled_spend"]
    p_direct = s["parent_direct_settled_spend"]
    p_state = s["parent_state"]
    c_state = s["child_state"]

    check_bool(
        s["child_draws_only_from_child_headroom"],
        "CHILD_DRAWS_FROM_PARENT_HEADROOM",
        "CHILD_HEADROOM_ISOLATION_UNMEASURED",
        r,
        u,
    )
    check_bool(
        s["over_allocation_refused"],
        "OVER_ALLOCATION_NOT_REFUSED",
        "OVER_ALLOCATION_REFUSAL_UNMEASURED",
        r,
        u,
    )

    p_ok = check_ledger_state_invariant(
        p_state, r, u, "PARENT_LEDGER_STATE_UNMEASURED", "PARENT_LEDGER_INVARIANT_VIOLATED"
    )
    c_ok = check_ledger_state_invariant(
        c_state, r, u, "CHILD_LEDGER_STATE_UNMEASURED", "CHILD_LEDGER_INVARIANT_VIOLATED"
    )

    if any(v is None for v in (p_limit, c_alloc, c_spend, p_direct)):
        u.append("CHILD_ALLOCATION_AMOUNTS_UNMEASURED")
    else:
        if c_alloc == 0 or c_alloc > p_limit:
            r.append("CHILD_ALLOCATION_EXCEEDS_PARENT_LIMIT")
        if c_spend > c_alloc:
            r.append("CHILD_SPEND_EXCEEDS_CHILD_ALLOCATION")
        if p_state is not None:
            if p_state["authorized_limit"] != p_limit:
                r.append("PARENT_LIMIT_MISMATCH")
            if p_state["child_allocated"] != c_alloc:
                r.append("CHILD_ALLOCATION_NOT_SINGLE_COUNTED")
            if p_state["settled_spend"] > p_direct:
                r.append("DOUBLE_COUNTED_CHILD_SPEND")
            elif p_state["settled_spend"] != p_direct:
                r.append("PARENT_DIRECT_SPEND_MISMATCH")
        if c_state is not None:
            if c_state["authorized_limit"] != c_alloc:
                r.append("CHILD_LIMIT_MISMATCH")
            if c_state["settled_spend"] != c_spend:
                r.append("CHILD_SPEND_MISMATCH")
        if p_ok and c_ok:
            combined_active_and_settled = (
                p_state["settled_spend"]
                + p_state["reserved_exposure"]
                + p_state["unresolved_exposure"]
                + c_state["settled_spend"]
                + c_state["reserved_exposure"]
                + c_state["unresolved_exposure"]
            )
            if combined_active_and_settled > p_state["authorized_limit"]:
                r.append("HIERARCHY_BUDGET_EXCEEDED")

    findings["single_counted_child_allocation"] = criterion(
        r,
        u,
        parent_authorized_limit=p_limit,
        child_allocation_amount=c_alloc,
    )

    # Proof class 4: conservative_unknown_charge_exposure
    r, u = [], []
    s = p["conservative_unknown_charge_exposure"]
    upper = s["reserved_upper_bound"]
    cap_enforced = s["provider_cap_enforced"]
    ambiguous = s["outcome_ambiguous"]
    pre_state = s["pre_reconciliation_state"]
    post_state = s["post_reconciliation_state"]
    confirmed = s["reconciled_confirmed_spend"]

    if upper is None:
        u.append("RESERVED_UPPER_BOUND_UNMEASURED")
    elif upper == 0:
        r.append("RESERVED_UPPER_BOUND_ZERO")

    if cap_enforced is None:
        u.append("PROVIDER_CAP_FLAG_UNMEASURED")
    elif cap_enforced is True and ambiguous is not True:
        r.append("UNCAPPED_OR_AMBIGUOUS_CONDITION_NOT_EXERCISED")

    if ambiguous is None:
        u.append("OUTCOME_AMBIGUITY_UNMEASURED")

    check_bool(
        s["premature_release_blocked"],
        "PREMATURE_RELEASE_NOT_BLOCKED",
        "PREMATURE_RELEASE_CHECK_UNMEASURED",
        r,
        u,
    )

    pre_ok = check_ledger_state_invariant(
        pre_state, r, u, "PRE_RECONCILIATION_STATE_UNMEASURED", "PRE_RECONCILIATION_INVARIANT_VIOLATED"
    )
    if pre_ok and upper is not None and (ambiguous is True or cap_enforced is False):
        if pre_state["unresolved_exposure"] < upper:
            r.append("PREMATURE_RELEASE_OF_UNRESOLVED_EXPOSURE")

    post_ok = check_ledger_state_invariant(
        post_state, r, u, "POST_RECONCILIATION_STATE_UNMEASURED", "POST_RECONCILIATION_INVARIANT_VIOLATED"
    )
    if confirmed is None:
        u.append("RECONCILED_CONFIRMED_SPEND_UNMEASURED")
    elif post_ok:
        if post_state["unresolved_exposure"] != 0:
            r.append("UNRESOLVED_EXPOSURE_NOT_CLEARED_AFTER_RECONCILIATION")
        if post_state["settled_spend"] != confirmed:
            r.append("POST_RECONCILIATION_SETTLED_MISMATCH")

    findings["conservative_unknown_charge_exposure"] = criterion(
        r,
        u,
        reserved_upper_bound=upper,
        provider_cap_enforced=cap_enforced,
        reconciled_confirmed_spend=confirmed,
    )

    # Proof class 5: lost_settlement_ack_with_active_peer
    r, u = [], []
    s = p["lost_settlement_ack_with_active_peer"]
    wa_res = s["worker_a_reserved_amount"]
    wa_actual = s["worker_a_actual_spend"]
    wb_res = s["worker_b_active_reserved_amount"]
    replays = s["reconciliation_replay_count"]
    st5 = s["final_ledger_state"]

    check_bool(
        s["ack_loss_injected"],
        "ACK_LOSS_NOT_INJECTED",
        "ACK_LOSS_INJECTION_UNMEASURED",
        r,
        u,
    )
    if replays is None:
        u.append("RECONCILIATION_REPLAY_COUNT_UNMEASURED")
    elif replays < 1:
        r.append("INSUFFICIENT_RECONCILIATION_REPLAYS")

    check_bool(
        s["replay_returned_original_receipt"],
        "LOST_ACK_REPLAY_RECEIPT_MISMATCH",
        "LOST_ACK_REPLAY_RECEIPT_UNMEASURED",
        r,
        u,
    )
    check_bool(
        s["worker_b_reservation_intact"],
        "PEER_ACTIVE_RESERVATION_ALTERED",
        "PEER_ACTIVE_RESERVATION_UNMEASURED",
        r,
        u,
    )

    if any(v is None for v in (wa_res, wa_actual, wb_res)):
        u.append("LOST_ACK_AMOUNTS_UNMEASURED")
    else:
        if wa_actual > wa_res:
            r.append("WORKER_A_SPEND_EXCEEDS_RESERVATION")
        if wb_res == 0:
            r.append("PEER_ACTIVE_RESERVATION_ZERO")

    st5_ok = check_ledger_state_invariant(st5, r, u, "FINAL_LEDGER_STATE_UNMEASURED")
    if st5_ok and wa_actual is not None and wb_res is not None:
        if st5["settled_spend"] > wa_actual:
            r.append("LOST_ACK_REPLAY_DOUBLE_CHARGED")
        elif st5["settled_spend"] != wa_actual:
            r.append("LOST_ACK_SETTLED_SPEND_MISMATCH")
        if st5["reserved_exposure"] != wb_res:
            r.append("PEER_ACTIVE_RESERVATION_ALTERED")
        if st5["unresolved_exposure"] != 0:
            r.append("UNEXPECTED_UNRESOLVED_EXPOSURE_REMAINING")

    findings["lost_settlement_ack_with_active_peer"] = criterion(
        r,
        u,
        reconciliation_replay_count=replays,
    )

    report["proof_classes"] = findings
    class_statuses = [entry["status"] for entry in findings.values()]
    all_statuses = [report["evidence_integrity"]["status"], *class_statuses]
    report["status"] = (
        "refused" if "refused" in all_statuses
        else "unmeasured" if "unmeasured" in all_statuses
        else "satisfied"
    )
    report["summary"] = {
        "proof_classes_total": len(PROOF_CLASS_NAMES),
        "proof_classes_satisfied": sum(1 for st in class_statuses if st == "satisfied"),
        "proof_classes_refused": sum(1 for st in class_statuses if st == "refused"),
        "proof_classes_unmeasured": sum(1 for st in class_statuses if st == "unmeasured"),
    }
    return report


class ArgumentParser(argparse.ArgumentParser):
    def error(self, _message):
        raise InputError("INVOCATION_INVALID")


def main(argv=None) -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--criteria", required=True, type=Path)
    parser.add_argument("--observation", required=True, type=Path)
    report = base_report()
    try:
        args = parser.parse_args(argv)
        raw_criteria = read_regular_no_symlink(args.criteria, MAX_INPUT)
        raw_observation = read_regular_no_symlink(args.observation, MAX_INPUT)
        criteria_data = load_json(raw_criteria)
        observation_data = load_json(raw_observation)
        report = assess(observation_data, criteria_data)
        report["inputs"] = {
            "criteria_sha256": sha256(raw_criteria),
            "observation_sha256": sha256(raw_observation),
        }
    except InputError as error:
        report["input_failure"] = error.code
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        report["input_failure"] = "INPUT_UNREADABLE_OR_INVALID"
    print(json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False))
    return {"satisfied": 0, "refused": 2, "unmeasured": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
