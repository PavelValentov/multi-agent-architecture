#!/usr/bin/env python3
"""Assess R2 repair acceptance-matrix audit records against frozen finite criteria.

Reads a structured component-level R2 repair observation and optionally
cross-checks it against a retained source-state snapshot. Writes only redacted
JSON to stdout. Satisfaction concerns the stated PostgreSQL component repair
matrix only; it does not execute PostgreSQL, authenticate provenance, establish
integrated R1+R2 task acceptance, prove OS/database crash recovery, or authorize
roadmap status promotion.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location(
    "r2_matrix_bounded_helpers", ROOT / "scripts/run_native_reader.py"
)
support = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(support)

MAX_INPUT = 1024 * 1024
MAX_ITEMS = 64
MAX_SUMMARY_CHARS = 512
REVISION = re.compile(r"[0-9a-f]{40}\Z")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}\Z")
MATRIX_SOURCE = re.compile(r"[A-Za-z0-9._/-]+(?:#[A-Za-z0-9._-]+)?\Z")

ALLOWED_CI_CONCLUSIONS = frozenset(("success", "failure", "cancelled", "skipped"))

CRITERIA_KEYS = frozenset((
    "version",
    "matrix_source",
    "repository",
    "required_cancellation_projections",
    "min_reconstruction_cycles",
    "require_isolated_postgresql",
    "require_zero_new_completion_effects",
    "expected_source_revision",
))

OBSERVATION_KEYS = frozenset((
    "version",
    "repository",
    "source_revision",
    "migration_id",
    "ci_conclusion",
    "postgresql_isolated_harness",
    "open_gaps",
    "boundaries",
))

OPEN_GAP_KEYS = frozenset(("id", "boundary", "summary"))

BOUNDARY_SPECS = {
    "cancellation_vs_result_write": frozenset((
        "both_winner_orderings_proven",
        "concurrent_race_proven",
        "typed_conflict_on_loser",
        "zero_partial_completion_writes",
        "unconditional_status_overwrite_guarded",
    )),
    "recorder_failure": frozenset((
        "covered_projections",
        "refused_late_result_with_failing_recorder",
        "zero_new_completion_effects",
    )),
    "cancel_then_reopen": frozenset((
        "fresh_attempt_and_higher_epoch",
        "stale_attempt_refused_zero_effects",
        "fresh_attempt_positive_commit",
    )),
    "contract_and_condition_change": frozenset((
        "contract_pointer_change_invalidates",
        "condition_metadata_assignee_updates_invalidate",
        "zero_new_completion_effects_on_refusal",
    )),
    "contract_aba_monotonic": frozenset((
        "monotonic_epoch_advances_on_aba",
        "stale_attempt_refused_after_return_to_a",
        "zero_new_completion_effects_on_refusal",
    )),
    "revocation_and_expiry": frozenset((
        "declared_clock_boundary_proven",
        "expiry_rechecked_post_lock",
        "revocation_refuses_stale_zero_effects",
        "revocation_fresh_reopen_positive_commit",
    )),
    "exact_retry_and_collision": frozenset((
        "exact_replay_after_invalidation_returns_original_receipt",
        "replay_emits_zero_duplicate_effects",
        "altered_payload_typed_collision",
    )),
    "repeated_reconstruction_and_recovery": frozenset((
        "reconstruction_cycles_observed",
        "survives_after_cancellation",
        "survives_after_revocation",
        "survives_after_expiry",
        "zero_new_completion_effects_on_refusal",
        "claims_os_or_db_crash_recovery_from_object_recreation",
    )),
    "migration_and_all_writers": frozenset((
        "epoch_decrease_rejected_by_db",
        "revocations_append_only_enforced",
        "idempotent_retry_preserves_epoch",
        "retry_idempotency_key_episode_scoped",
    )),
}

BOUNDARY_NAMES = tuple(BOUNDARY_SPECS.keys())


class InputError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def is_strict_int(value) -> bool:
    return type(value) is int


def is_opt_bool(value) -> bool:
    return value is None or type(value) is bool


def is_identifier(value) -> bool:
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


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


def check_bool(value, refusal_code: str, unknown_code: str, refusals: list[str], unknown: list[str]) -> None:
    if value is True:
        return
    if value is False:
        refusals.append(refusal_code)
    else:
        unknown.append(unknown_code)


def base_report() -> dict:
    return {
        "version": 1,
        "check": "r2-repair-acceptance-matrix",
        "status": "unmeasured",
        "evidence_integrity": {},
        "boundaries": {},
        "summary": {},
        "scope": "component-level R2 repair acceptance matrix (PostgreSQL service and migration boundary only)",
        "evidence_origin": "caller-supplied audit record; provenance and live execution are not independently authenticated",
        "integrated_r1_r2_task_path": "not_assessed",
        "os_db_crash_recovery": "not_assessed",
        "production_acceptance": "not_assessed",
        "roadmap_promotion_authorized": False,
        "raw_content_emitted": False,
    }


def validate_criteria(value) -> dict:
    if not isinstance(value, dict) or set(value) != CRITERIA_KEYS:
        raise InputError("CRITERIA_FIELDS_INVALID")
    if (not is_strict_int(value["version"]) or value["version"] != 1
            or not isinstance(value["matrix_source"], str)
            or not MATRIX_SOURCE.fullmatch(value["matrix_source"])
            or ".." in value["matrix_source"]
            or value["matrix_source"].startswith("/")
            or not isinstance(value["repository"], str)
            or not REPO.fullmatch(value["repository"])
            or not is_strict_int(value["min_reconstruction_cycles"])
            or not 1 <= value["min_reconstruction_cycles"] <= 32
            or value["require_isolated_postgresql"] is not True
            or value["require_zero_new_completion_effects"] is not True):
        raise InputError("CRITERIA_VALUE_INVALID")
    expected_rev = value["expected_source_revision"]
    if expected_rev is not None and (not isinstance(expected_rev, str) or not REVISION.fullmatch(expected_rev)):
        raise InputError("CRITERIA_VALUE_INVALID")
    projections = value["required_cancellation_projections"]
    if (not isinstance(projections, list) or not 0 < len(projections) <= MAX_ITEMS
            or any(not is_identifier(item) for item in projections)
            or len(projections) != len(set(projections))):
        raise InputError("CRITERIA_PROJECTIONS_INVALID")
    return value


def validate_observation(value) -> dict:
    if not isinstance(value, dict) or set(value) != OBSERVATION_KEYS:
        raise InputError("OBSERVATION_FIELDS_INVALID")
    if (not is_strict_int(value["version"]) or value["version"] != 1
            or not isinstance(value["repository"], str)
            or not REPO.fullmatch(value["repository"])
            or not isinstance(value["source_revision"], str)
            or not REVISION.fullmatch(value["source_revision"])
            or not is_opt_bool(value["postgresql_isolated_harness"])):
        raise InputError("OBSERVATION_VALUE_INVALID")
    migration_id = value["migration_id"]
    if migration_id is not None and not is_identifier(migration_id):
        raise InputError("OBSERVATION_VALUE_INVALID")
    ci_conclusion = value["ci_conclusion"]
    if ci_conclusion is not None and ci_conclusion not in ALLOWED_CI_CONCLUSIONS:
        raise InputError("OBSERVATION_VALUE_INVALID")

    open_gaps = value["open_gaps"]
    if not isinstance(open_gaps, list) or len(open_gaps) > MAX_ITEMS:
        raise InputError("OBSERVATION_OPEN_GAPS_INVALID")
    seen_gap_ids = set()
    for gap in open_gaps:
        if not isinstance(gap, dict) or set(gap) != OPEN_GAP_KEYS:
            raise InputError("OBSERVATION_OPEN_GAPS_INVALID")
        if (not is_identifier(gap["id"]) or gap["id"] in seen_gap_ids
                or gap["boundary"] not in BOUNDARY_SPECS
                or not isinstance(gap["summary"], str)
                or not 0 < len(gap["summary"].strip()) <= MAX_SUMMARY_CHARS):
            raise InputError("OBSERVATION_OPEN_GAPS_INVALID")
        seen_gap_ids.add(gap["id"])

    boundaries = value["boundaries"]
    if not isinstance(boundaries, dict) or set(boundaries) != set(BOUNDARY_SPECS):
        raise InputError("OBSERVATION_BOUNDARIES_INVALID")

    for name, expected_keys in BOUNDARY_SPECS.items():
        section = boundaries[name]
        if not isinstance(section, dict) or set(section) != expected_keys:
            raise InputError("OBSERVATION_FIELDS_INVALID")
        for key, item in section.items():
            if name == "recorder_failure" and key == "covered_projections":
                if item is not None:
                    if (not isinstance(item, list) or len(item) > MAX_ITEMS
                            or any(not is_identifier(p) for p in item)
                            or len(item) != len(set(item))):
                        raise InputError("OBSERVATION_VALUE_INVALID")
            elif name == "repeated_reconstruction_and_recovery" and key == "reconstruction_cycles_observed":
                if item is not None and (not is_strict_int(item) or not 0 <= item <= 1024):
                    raise InputError("OBSERVATION_VALUE_INVALID")
            elif (name == "repeated_reconstruction_and_recovery"
                  and key == "claims_os_or_db_crash_recovery_from_object_recreation"):
                if type(item) is not bool:
                    raise InputError("OBSERVATION_VALUE_INVALID")
            else:
                if not is_opt_bool(item):
                    raise InputError("OBSERVATION_VALUE_INVALID")
    return value


def validate_source_state(value) -> dict:
    if not isinstance(value, dict) or not isinstance(value.get("muneral"), dict):
        raise InputError("SOURCE_STATE_INVALID")
    muneral = value["muneral"]
    repo = muneral.get("repository")
    current_main = muneral.get("current_main")
    ci_deploy = muneral.get("ci_and_deploy")
    gaps = muneral.get("remaining_acceptance_gaps")
    if (not isinstance(repo, str) or not REPO.fullmatch(repo)
            or not isinstance(current_main, dict)
            or not isinstance(current_main.get("sha"), str)
            or not REVISION.fullmatch(current_main["sha"])
            or not isinstance(ci_deploy, dict)
            or ci_deploy.get("conclusion") not in ALLOWED_CI_CONCLUSIONS
            or not isinstance(gaps, list) or len(gaps) > MAX_ITEMS):
        raise InputError("SOURCE_STATE_INVALID")
    gap_ids = []
    for entry in gaps:
        if not isinstance(entry, dict) or not is_identifier(entry.get("id")):
            raise InputError("SOURCE_STATE_INVALID")
        gap_ids.append(entry["id"])
    if len(gap_ids) != len(set(gap_ids)):
        raise InputError("SOURCE_STATE_INVALID")
    deploy_obs = ci_deploy.get("deploy_observations")
    migration_applied = None
    if isinstance(deploy_obs, dict) and deploy_obs.get("migration_applied") is not None:
        if not is_identifier(deploy_obs["migration_applied"]):
            raise InputError("SOURCE_STATE_INVALID")
        migration_applied = deploy_obs["migration_applied"]
    return {
        "repository": repo,
        "source_revision": current_main["sha"],
        "ci_conclusion": ci_deploy["conclusion"],
        "migration_applied": migration_applied,
        "remaining_gap_ids": gap_ids,
    }


def assess(observation: dict, criteria: dict, source_state: dict | None = None) -> dict:
    criteria = validate_criteria(criteria)
    observation = validate_observation(observation)
    checked_source = validate_source_state(source_state) if source_state is not None else None

    report = base_report()
    report["repository"] = observation["repository"]
    report["source_revision"] = observation["source_revision"]
    report["matrix_source"] = criteria["matrix_source"]

    # 1. Evidence integrity & source-state cross-check
    integrity_refusals: list[str] = []
    integrity_unknown: list[str] = []
    if observation["repository"] != criteria["repository"]:
        integrity_refusals.append("REPOSITORY_MISMATCH")
    if (criteria["expected_source_revision"] is not None
            and observation["source_revision"] != criteria["expected_source_revision"]):
        integrity_refusals.append("SOURCE_REVISION_MISMATCH")

    check_bool(
        observation["postgresql_isolated_harness"],
        "NOT_ISOLATED_POSTGRESQL_HARNESS",
        "POSTGRESQL_HARNESS_UNMEASURED",
        integrity_refusals,
        integrity_unknown,
    )
    if observation["migration_id"] is None:
        integrity_unknown.append("MIGRATION_UNMEASURED")
    if observation["ci_conclusion"] is None:
        integrity_unknown.append("CI_CONCLUSION_UNMEASURED")
    elif observation["ci_conclusion"] != "success":
        integrity_refusals.append("CI_RUN_NOT_SUCCESS")

    obs_gap_ids = {gap["id"] for gap in observation["open_gaps"]}
    if checked_source is not None:
        if observation["repository"] != checked_source["repository"]:
            integrity_refusals.append("SOURCE_STATE_REPOSITORY_MISMATCH")
        if observation["source_revision"] != checked_source["source_revision"]:
            integrity_refusals.append("SOURCE_STATE_REVISION_MISMATCH")
        if observation["ci_conclusion"] != checked_source["ci_conclusion"]:
            integrity_refusals.append("SOURCE_STATE_CI_CONCLUSION_MISMATCH")
        if (checked_source["migration_applied"] is not None
                and observation["migration_id"] != checked_source["migration_applied"]):
            integrity_refusals.append("SOURCE_STATE_MIGRATION_MISMATCH")
        for required_gap_id in checked_source["remaining_gap_ids"]:
            if required_gap_id not in obs_gap_ids:
                integrity_refusals.append(f"SOURCE_STATE_GAP_OMITTED:{required_gap_id}")

    report["evidence_integrity"] = criterion(
        integrity_refusals,
        integrity_unknown,
        source_state_checked=checked_source is not None,
    )

    gaps_by_boundary: dict[str, list[str]] = {name: [] for name in BOUNDARY_NAMES}
    for gap in observation["open_gaps"]:
        gaps_by_boundary[gap["boundary"]].append(gap["id"])

    b = observation["boundaries"]
    findings: dict[str, dict] = {}

    def apply_open_gaps(name: str, refusals: list[str]) -> list[str]:
        attached = sorted(gaps_by_boundary[name])
        for gap_id in attached:
            refusals.append(f"OPEN_AUDIT_GAP:{gap_id}")
        return attached

    # Boundary 1: cancellation_vs_result_write
    r, u = [], []
    s = b["cancellation_vs_result_write"]
    check_bool(s["both_winner_orderings_proven"], "WINNER_ORDERINGS_NOT_PROVEN", "WINNER_ORDERINGS_UNMEASURED", r, u)
    check_bool(s["concurrent_race_proven"], "CONCURRENT_RACE_NOT_PROVEN", "CONCURRENT_RACE_UNMEASURED", r, u)
    check_bool(s["typed_conflict_on_loser"], "TYPED_CONFLICT_MISSING", "TYPED_CONFLICT_UNMEASURED", r, u)
    check_bool(s["zero_partial_completion_writes"], "PARTIAL_COMPLETION_WRITES_OBSERVED", "PARTIAL_COMPLETION_WRITES_UNMEASURED", r, u)
    check_bool(s["unconditional_status_overwrite_guarded"], "UNCONDITIONAL_UPDATE_STATUS_UNGUARDED", "UNCONDITIONAL_UPDATE_STATUS_UNMEASURED", r, u)
    findings["cancellation_vs_result_write"] = criterion(r, u, open_gap_ids=apply_open_gaps("cancellation_vs_result_write", r))

    # Boundary 2: recorder_failure
    r, u = [], []
    s = b["recorder_failure"]
    covered = s["covered_projections"]
    if covered is None:
        u.append("CANCELLATION_PROJECTIONS_UNMEASURED")
    else:
        covered_set = set(covered)
        for projection in criteria["required_cancellation_projections"]:
            if projection not in covered_set:
                r.append(f"MISSING_CANCELLATION_PROJECTION:{projection}")
    check_bool(s["refused_late_result_with_failing_recorder"], "LATE_RESULT_ACCEPTED_ON_RECORDER_FAILURE", "RECORDER_FAILURE_REFUSAL_UNMEASURED", r, u)
    check_bool(s["zero_new_completion_effects"], "NEW_COMPLETION_EFFECTS_ON_REFUSAL", "COMPLETION_EFFECTS_UNMEASURED", r, u)
    findings["recorder_failure"] = criterion(
        r,
        u,
        covered_projections=sorted(covered) if covered is not None else None,
        open_gap_ids=apply_open_gaps("recorder_failure", r),
    )

    # Boundary 3: cancel_then_reopen
    r, u = [], []
    s = b["cancel_then_reopen"]
    check_bool(s["fresh_attempt_and_higher_epoch"], "REOPEN_REUSES_ATTEMPT_OR_EPOCH", "REOPEN_EPOCH_UNMEASURED", r, u)
    check_bool(s["stale_attempt_refused_zero_effects"], "STALE_ATTEMPT_ACCEPTED_AFTER_REOPEN", "STALE_ATTEMPT_REFUSAL_UNMEASURED", r, u)
    check_bool(s["fresh_attempt_positive_commit"], "FRESH_ATTEMPT_POSITIVE_CONTROL_FAILED", "FRESH_ATTEMPT_POSITIVE_CONTROL_UNMEASURED", r, u)
    findings["cancel_then_reopen"] = criterion(r, u, open_gap_ids=apply_open_gaps("cancel_then_reopen", r))

    # Boundary 4: contract_and_condition_change
    r, u = [], []
    s = b["contract_and_condition_change"]
    check_bool(s["contract_pointer_change_invalidates"], "CONTRACT_POINTER_CHANGE_NOT_INVALIDATING", "CONTRACT_POINTER_CHANGE_UNMEASURED", r, u)
    check_bool(s["condition_metadata_assignee_updates_invalidate"], "CONDITION_OR_ASSIGNEE_CHANGE_NOT_INVALIDATING", "CONDITION_OR_ASSIGNEE_CHANGE_UNMEASURED", r, u)
    check_bool(s["zero_new_completion_effects_on_refusal"], "NEW_COMPLETION_EFFECTS_ON_REFUSAL", "COMPLETION_EFFECTS_UNMEASURED", r, u)
    findings["contract_and_condition_change"] = criterion(r, u, open_gap_ids=apply_open_gaps("contract_and_condition_change", r))

    # Boundary 5: contract_aba_monotonic
    r, u = [], []
    s = b["contract_aba_monotonic"]
    check_bool(s["monotonic_epoch_advances_on_aba"], "ABA_EPOCH_NOT_MONOTONIC", "ABA_EPOCH_UNMEASURED", r, u)
    check_bool(s["stale_attempt_refused_after_return_to_a"], "STALE_ATTEMPT_ACCEPTED_AFTER_ABA", "ABA_STALE_REFUSAL_UNMEASURED", r, u)
    check_bool(s["zero_new_completion_effects_on_refusal"], "NEW_COMPLETION_EFFECTS_ON_REFUSAL", "COMPLETION_EFFECTS_UNMEASURED", r, u)
    findings["contract_aba_monotonic"] = criterion(r, u, open_gap_ids=apply_open_gaps("contract_aba_monotonic", r))

    # Boundary 6: revocation_and_expiry
    r, u = [], []
    s = b["revocation_and_expiry"]
    check_bool(s["declared_clock_boundary_proven"], "DECLARED_CLOCK_BOUNDARY_FAILED", "DECLARED_CLOCK_BOUNDARY_UNMEASURED", r, u)
    check_bool(s["expiry_rechecked_post_lock"], "PRE_LOCK_EXPIRY_CLOCK_SAMPLING", "POST_LOCK_EXPIRY_UNMEASURED", r, u)
    check_bool(s["revocation_refuses_stale_zero_effects"], "REVOCATION_STALE_REFUSAL_FAILED", "REVOCATION_STALE_REFUSAL_UNMEASURED", r, u)
    check_bool(s["revocation_fresh_reopen_positive_commit"], "REVOCATION_REOPEN_POSITIVE_CONTROL_MISSING", "REVOCATION_REOPEN_POSITIVE_CONTROL_UNMEASURED", r, u)
    findings["revocation_and_expiry"] = criterion(r, u, open_gap_ids=apply_open_gaps("revocation_and_expiry", r))

    # Boundary 7: exact_retry_and_collision
    r, u = [], []
    s = b["exact_retry_and_collision"]
    check_bool(s["exact_replay_after_invalidation_returns_original_receipt"], "EXACT_REPLAY_BROKEN_AFTER_INVALIDATION", "EXACT_REPLAY_UNMEASURED", r, u)
    check_bool(s["replay_emits_zero_duplicate_effects"], "REPLAY_EMITTED_DUPLICATE_EFFECTS", "REPLAY_EFFECTS_UNMEASURED", r, u)
    check_bool(s["altered_payload_typed_collision"], "ALTERED_PAYLOAD_COLLISION_NOT_TYPED", "ALTERED_PAYLOAD_COLLISION_UNMEASURED", r, u)
    findings["exact_retry_and_collision"] = criterion(r, u, open_gap_ids=apply_open_gaps("exact_retry_and_collision", r))

    # Boundary 8: repeated_reconstruction_and_recovery
    r, u = [], []
    s = b["repeated_reconstruction_and_recovery"]
    cycles = s["reconstruction_cycles_observed"]
    if cycles is None:
        u.append("RECONSTRUCTION_CYCLES_UNMEASURED")
    elif cycles < criteria["min_reconstruction_cycles"]:
        r.append("INSUFFICIENT_RECONSTRUCTION_CYCLES")
    check_bool(s["survives_after_cancellation"], "RECONSTRUCTION_CANCELLATION_NOT_COVERED", "RECONSTRUCTION_CANCELLATION_UNMEASURED", r, u)
    check_bool(s["survives_after_revocation"], "RECONSTRUCTION_REVOCATION_NOT_COVERED", "RECONSTRUCTION_REVOCATION_UNMEASURED", r, u)
    check_bool(s["survives_after_expiry"], "RECONSTRUCTION_EXPIRY_NOT_COVERED", "RECONSTRUCTION_EXPIRY_UNMEASURED", r, u)
    check_bool(s["zero_new_completion_effects_on_refusal"], "NEW_COMPLETION_EFFECTS_ON_REFUSAL", "COMPLETION_EFFECTS_UNMEASURED", r, u)
    if s["claims_os_or_db_crash_recovery_from_object_recreation"]:
        r.append("OVERCLAIMED_CRASH_RECOVERY_SCOPE")
    findings["repeated_reconstruction_and_recovery"] = criterion(
        r,
        u,
        reconstruction_cycles_observed=cycles,
        open_gap_ids=apply_open_gaps("repeated_reconstruction_and_recovery", r),
    )

    # Boundary 9: migration_and_all_writers
    r, u = [], []
    s = b["migration_and_all_writers"]
    check_bool(s["epoch_decrease_rejected_by_db"], "DB_EPOCH_MONOTONICITY_NOT_ENFORCED", "DB_EPOCH_MONOTONICITY_UNMEASURED", r, u)
    check_bool(s["revocations_append_only_enforced"], "REVOCATIONS_APPEND_ONLY_NOT_ENFORCED", "REVOCATIONS_APPEND_ONLY_UNMEASURED", r, u)
    check_bool(s["idempotent_retry_preserves_epoch"], "IDEMPOTENT_RETRY_MUTATES_EPOCH", "IDEMPOTENT_RETRY_EPOCH_UNMEASURED", r, u)
    check_bool(s["retry_idempotency_key_episode_scoped"], "RETRY_IDEMPOTENCY_KEY_NOT_EPISODE_SCOPED", "RETRY_IDEMPOTENCY_KEY_SCOPE_UNMEASURED", r, u)
    findings["migration_and_all_writers"] = criterion(r, u, open_gap_ids=apply_open_gaps("migration_and_all_writers", r))

    report["boundaries"] = findings
    boundary_statuses = [entry["status"] for entry in findings.values()]
    all_statuses = [report["evidence_integrity"]["status"], *boundary_statuses]
    report["status"] = (
        "refused" if "refused" in all_statuses
        else "unmeasured" if "unmeasured" in all_statuses
        else "satisfied"
    )
    report["summary"] = {
        "boundaries_total": len(BOUNDARY_NAMES),
        "boundaries_satisfied": sum(1 for st in boundary_statuses if st == "satisfied"),
        "boundaries_refused": sum(1 for st in boundary_statuses if st == "refused"),
        "boundaries_unmeasured": sum(1 for st in boundary_statuses if st == "unmeasured"),
        "open_gap_ids": sorted(obs_gap_ids),
    }
    return report


class ArgumentParser(argparse.ArgumentParser):
    def error(self, _message):
        raise InputError("INVOCATION_INVALID")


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


def main(argv=None) -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--criteria", required=True, type=Path)
    parser.add_argument("--observation", required=True, type=Path)
    parser.add_argument("--source-state", type=Path, default=None)
    report = base_report()
    try:
        args = parser.parse_args(argv)
        raw_criteria = read_regular_no_symlink(args.criteria, MAX_INPUT)
        raw_observation = read_regular_no_symlink(args.observation, MAX_INPUT)
        criteria_data = support.load_json(raw_criteria)
        observation_data = support.load_json(raw_observation)
        source_state_data = None
        source_state_hash = None
        if args.source_state is not None:
            raw_source_state = read_regular_no_symlink(args.source_state, MAX_INPUT)
            source_state_data = support.load_json(raw_source_state)
            source_state_hash = support.sha256(raw_source_state)
        report = assess(observation_data, criteria_data, source_state=source_state_data)
        inputs = {
            "criteria_sha256": support.sha256(raw_criteria),
            "observation_sha256": support.sha256(raw_observation),
        }
        if source_state_hash is not None:
            inputs["source_state_sha256"] = source_state_hash
        report["inputs"] = inputs
    except InputError as error:
        report["input_failure"] = error.code
    except support.Failure as error:
        report["input_failure"] = error.code
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        report["input_failure"] = "INPUT_UNREADABLE_OR_INVALID"
    print(json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False))
    return {"satisfied": 0, "refused": 2, "unmeasured": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
