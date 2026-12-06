from __future__ import annotations

import unittest
from dataclasses import replace

from probe import (
    AcceptanceStore,
    ExecutionConditions,
    RejectReason,
    Rejected,
    ResultEnvelope,
    TaskStatus,
    legacy_attempt_only_accepts,
    unified_task_attempt_accepts,
)


TASK_ID = "task-1"
ATTEMPT_ID = "attempt-1"
AUTHORITY_ID = "grant-1"
PRINCIPAL_ID = "agent-a"


def base_conditions() -> ExecutionConditions:
    return ExecutionConditions(
        arguments_digest="args-sha256-v1",
        recipient="agent-a",
        contract_version="contract-v3",
    )


class AttemptBoundResultAcceptanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.store = AcceptanceStore()
        self.store.register_authority(
            AUTHORITY_ID,
            PRINCIPAL_ID,
            revision=3,
            expires_at_ms=10_000,
        )
        self.store.register_task(TASK_ID, revision=7, conditions=base_conditions())
        self.store.start_attempt(
            TASK_ID,
            ATTEMPT_ID,
            AUTHORITY_ID,
            authority_revision=3,
            principal_id=PRINCIPAL_ID,
        )
        self.envelope = ResultEnvelope(
            result_id="result-1",
            task_id=TASK_ID,
            attempt_id=ATTEMPT_ID,
            task_revision=7,
            authority_id=AUTHORITY_ID,
            authority_revision=3,
            principal_id=PRINCIPAL_ID,
            conditions=base_conditions(),
            payload_digest="payload-sha256-v1",
        )

    def assert_rejected(self, reason: RejectReason, callback) -> None:
        with self.assertRaises(Rejected) as raised:
            callback()
        self.assertEqual(raised.exception.reason, reason)

    def test_01_split_plane_gap_is_reproduced(self) -> None:
        self.assertTrue(
            legacy_attempt_only_accepts(
                task_status=TaskStatus.CANCELLED,
                attempt_running=True,
            )
        )

    def test_02_unified_guard_blocks_same_split_plane_state(self) -> None:
        self.assertFalse(
            unified_task_attempt_accepts(
                task_status=TaskStatus.CANCELLED,
                attempt_running=True,
            )
        )

    def test_03_current_attempt_result_is_accepted_atomically(self) -> None:
        disposition, receipt = self.store.accept_result_atomic(self.envelope, 2_000)
        self.assertEqual(disposition, "accepted")
        self.assertEqual(receipt.accepted_task_revision, 7)
        self.assertEqual(receipt.resulting_task_revision, 8)
        self.assertEqual(self.store.tasks[TASK_ID].status, TaskStatus.REVIEW)
        self.assertIsNone(self.store.tasks[TASK_ID].active_attempt_id)
        self.assertFalse(self.store.attempts[ATTEMPT_ID].active)

    def test_04_exact_duplicate_is_idempotent(self) -> None:
        first = self.store.accept_result_atomic(self.envelope, 2_000)
        duplicate = self.store.accept_result_atomic(self.envelope, 2_100)
        self.assertEqual(duplicate[0], "duplicate")
        self.assertEqual(duplicate[1], first[1])
        self.assertEqual(self.store.tasks[TASK_ID].revision, 8)

    def test_05_conflicting_result_id_is_rejected(self) -> None:
        self.store.accept_result_atomic(self.envelope, 2_000)
        conflicting = replace(
            self.envelope,
            payload_digest="payload-sha256-v2",
        )
        self.assert_rejected(
            RejectReason.CONFLICTING_RESULT_ID,
            lambda: self.store.accept_result_atomic(conflicting, 2_100),
        )

    def test_06_cancel_between_preflight_and_commit_rejects(self) -> None:
        permit = self.store.preflight_result(self.envelope, 2_000)
        self.store.cancel_task(TASK_ID)
        self.assert_rejected(
            RejectReason.TASK_NOT_ACCEPTING_RESULTS,
            lambda: self.store.commit_result(permit, self.envelope, 2_100),
        )
        self.assertNotIn(self.envelope.result_id, self.store.receipts)

    def test_07_cancelled_task_rejects_direct_late_result(self) -> None:
        self.store.cancel_task(TASK_ID)
        self.assert_rejected(
            RejectReason.TASK_NOT_ACCEPTING_RESULTS,
            lambda: self.store.accept_result_atomic(self.envelope, 2_100),
        )

    def test_08_reopen_rejects_previous_attempt(self) -> None:
        self.store.cancel_task(TASK_ID)
        self.store.reopen_task(TASK_ID)
        self.store.start_attempt(
            TASK_ID,
            "attempt-2",
            AUTHORITY_ID,
            authority_revision=3,
            principal_id=PRINCIPAL_ID,
        )
        self.assert_rejected(
            RejectReason.ATTEMPT_MISMATCH,
            lambda: self.store.accept_result_atomic(self.envelope, 2_100),
        )

    def test_09_new_attempt_after_reopen_can_complete(self) -> None:
        self.store.cancel_task(TASK_ID)
        self.store.reopen_task(TASK_ID)
        self.store.start_attempt(
            TASK_ID,
            "attempt-2",
            AUTHORITY_ID,
            authority_revision=3,
            principal_id=PRINCIPAL_ID,
        )
        current = replace(
            self.envelope,
            result_id="result-2",
            attempt_id="attempt-2",
            task_revision=9,
        )
        self.assertEqual(
            self.store.accept_result_atomic(current, 2_100)[0],
            "accepted",
        )

    def test_10_revocation_between_preflight_and_commit_is_enforced(self) -> None:
        permit = self.store.preflight_result(self.envelope, 2_000)
        self.store.revoke_authority(AUTHORITY_ID)
        self.assert_rejected(
            RejectReason.AUTHORITY_REVOKED,
            lambda: self.store.commit_result(permit, self.envelope, 2_100),
        )

    def test_11_authority_rotation_invalidates_attempt_binding(self) -> None:
        self.store.rotate_authority(AUTHORITY_ID, 4)
        self.assert_rejected(
            RejectReason.AUTHORITY_REVISION_MISMATCH,
            lambda: self.store.accept_result_atomic(self.envelope, 2_100),
        )

    def test_12_changed_arguments_invalidate_attempt(self) -> None:
        changed = replace(
            base_conditions(),
            arguments_digest="args-sha256-v2",
        )
        self.store.change_conditions(TASK_ID, changed)
        self.assert_rejected(
            RejectReason.TASK_NOT_ACCEPTING_RESULTS,
            lambda: self.store.accept_result_atomic(self.envelope, 2_100),
        )

    def test_13_changed_recipient_invalidates_attempt(self) -> None:
        changed = replace(base_conditions(), recipient="agent-b")
        self.store.change_conditions(TASK_ID, changed)
        self.assert_rejected(
            RejectReason.TASK_NOT_ACCEPTING_RESULTS,
            lambda: self.store.accept_result_atomic(self.envelope, 2_100),
        )

    def test_14_changed_contract_version_invalidates_attempt(self) -> None:
        changed = replace(base_conditions(), contract_version="contract-v4")
        self.store.change_conditions(TASK_ID, changed)
        self.assert_rejected(
            RejectReason.TASK_NOT_ACCEPTING_RESULTS,
            lambda: self.store.accept_result_atomic(self.envelope, 2_100),
        )

    def test_15_expired_authority_rejects_result(self) -> None:
        self.assert_rejected(
            RejectReason.AUTHORITY_EXPIRED,
            lambda: self.store.accept_result_atomic(self.envelope, 10_000),
        )

    def test_16_wrong_principal_rejects_result(self) -> None:
        wrong = replace(self.envelope, principal_id="agent-b")
        self.assert_rejected(
            RejectReason.PRINCIPAL_MISMATCH,
            lambda: self.store.accept_result_atomic(wrong, 2_100),
        )

    def test_17_stale_task_revision_rejects_result(self) -> None:
        stale = replace(self.envelope, task_revision=6)
        self.assert_rejected(
            RejectReason.TASK_REVISION_MISMATCH,
            lambda: self.store.accept_result_atomic(stale, 2_100),
        )

    def test_18_permit_cannot_be_reused_for_modified_payload(self) -> None:
        permit = self.store.preflight_result(self.envelope, 2_000)
        modified = replace(
            self.envelope,
            payload_digest="substituted-payload",
        )
        self.assert_rejected(
            RejectReason.PERMIT_MISMATCH,
            lambda: self.store.commit_result(permit, modified, 2_100),
        )

    def test_19_condition_binding_is_unambiguous(self) -> None:
        first = ExecutionConditions("ab", "c", "d")
        second = ExecutionConditions("a", "bc", "d")
        self.assertNotEqual(first.binding(), second.binding())


if __name__ == "__main__":
    unittest.main()
