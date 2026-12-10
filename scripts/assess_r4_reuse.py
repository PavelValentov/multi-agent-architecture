#!/usr/bin/env python3
"""Assess offline R4 Scrutator-first retrieval, reuse-eligibility, and fallback decisions.

Evaluates caller-supplied offline candidate-retrieval records against frozen R4
eligibility and fallback criteria derived from docs/research/ROADMAP-CLOSURE.md
section 7. Uses the Python 3 standard library only and writes only redacted JSON
to stdout.

Scope limits: this evaluator checks offline decision records only. It does not
perform live Scrutator retrieval, execute candidate code or LLMs, run the
comparative 900-trial workload, establish production adoption, or authorize
roadmap status promotion.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


sys.dont_write_bytecode = True

MAX_INPUT = 1024 * 1024
MAX_ITEMS = 64
MAX_SUMMARY_CHARS = 512

IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}\Z")
PINNED_REVISION = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:@/-]{0,159}\Z")
PROCEDURE_SOURCE = re.compile(r"[A-Za-z0-9._/-]+(?:#[A-Za-z0-9._-]+)?\Z")

ALLOWED_RETRIEVAL_STATUSES = frozenset(("ok", "retrieval_error", "unavailable"))
RETRIEVAL_FAILURE_STATUSES = frozenset(("retrieval_error", "unavailable"))

ALLOWED_DECISIONS = frozenset((
    "reuse_without_llm_generation",
    "fallback_to_llm",
    "refuse_fallback_not_permitted",
    "refused_policy_violation",
    "unmeasured",
))

ALLOWED_CAUSES = frozenset((
    "retrieval_failure",
    "absence",
    "ambiguity",
    "stale_revision",
    "missing_evidence",
    "effect_exceeds_allowance",
    "io_mismatch",
    "task_mismatch",
    "cached_authority_rejected",
    "scrutator_not_queried",
    "unmeasured",
))

# Deterministic security-first priority order when multiple rejection causes
# appear across rejected candidates in a single case.
REJECTION_CAUSE_PRIORITY = (
    "cached_authority_rejected",
    "effect_exceeds_allowance",
    "stale_revision",
    "missing_evidence",
    "io_mismatch",
    "task_mismatch",
)

CRITERIA_KEYS = frozenset((
    "version",
    "procedure_source",
    "require_scrutator_first",
    "require_unique_eligible_candidate",
    "require_retrieval_failure_distinct_from_cache_miss",
    "forbid_cached_candidate_authority",
    "require_pinned_revisions",
    "require_accepted_evidence",
    "require_effect_subset",
    "require_all_reference_expectations_match",
))

CASES_DOC_KEYS = frozenset((
    "version",
    "corpus_id",
    "cases",
))

CASE_KEYS = frozenset((
    "case_id",
    "description",
    "request",
    "retrieval",
    "expected",
))

REQUEST_KEYS = frozenset((
    "task_signature",
    "input_contract",
    "output_contract",
    "pinned_source_revision",
    "pinned_dependencies",
    "permitted_effects",
    "llm_fallback_permitted",
))

RETRIEVAL_KEYS = frozenset((
    "scrutator_queried",
    "index_snapshot_id",
    "status",
    "error_code",
    "candidates",
))

CANDIDATE_KEYS = frozenset((
    "candidate_id",
    "task_signature",
    "input_contract",
    "output_contract",
    "source_revision",
    "dependency_revisions",
    "accepted_evidence_present",
    "accepted_evidence_ref",
    "permitted_effects",
    "claims_execution_authority",
    "current_authority_bound",
))

EXPECTED_KEYS = frozenset((
    "decision",
    "cause",
    "selected_candidate_id",
    "llm_generation_avoided",
    "retrieval_failure_distinct_from_cache_miss",
    "cached_candidate_supplies_authority",
))

NOT_ASSESSED = [
    "live_scrutator_retrieval",
    "comparative_900_trial_workload",
    "production_adoption",
]


class InputError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def strict_object(pairs: list[tuple[str, object]]) -> dict:
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise InputError("DUPLICATE_JSON_KEY")
        result[key] = value
    return result


def invalid_constant(_value: str) -> None:
    raise InputError("NONFINITE_JSON_VALUE")


def load_json(raw: bytes) -> object:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InputError("INVALID_UTF8_INPUT") from exc
    try:
        return json.loads(
            text,
            object_pairs_hook=strict_object,
            parse_constant=invalid_constant,
        )
    except InputError:
        raise
    except (ValueError, RecursionError) as exc:
        raise InputError("INVALID_JSON_INPUT") from exc


def is_strict_int(value: object) -> bool:
    return type(value) is int


def is_strict_bool(value: object) -> bool:
    return type(value) is bool


def is_opt_bool(value: object) -> bool:
    return value is None or type(value) is bool


def is_identifier(value: object) -> bool:
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def is_pinned_revision(value: object) -> bool:
    return isinstance(value, str) and PINNED_REVISION.fullmatch(value) is not None


def is_unique_identifier_list(value: object, *, allow_empty: bool = True) -> bool:
    if not isinstance(value, list) or len(value) > MAX_ITEMS:
        return False
    if not allow_empty and len(value) == 0:
        return False
    if any(not is_identifier(item) for item in value):
        return False
    return len(value) == len(set(value))


def is_pinned_dep_map(value: object) -> bool:
    if not isinstance(value, dict) or len(value) > MAX_ITEMS:
        return False
    for key, rev in value.items():
        if not is_identifier(key) or not is_pinned_revision(rev):
            return False
    return True


def base_report() -> dict:
    return {
        "version": 1,
        "check": "r4-reuse-decision-evaluator",
        "status": "unmeasured",
        "procedure_source": None,
        "corpus_id": None,
        "cases": [],
        "summary": {},
        "scope": "offline R4 Scrutator-first candidate retrieval, reuse-eligibility, and fallback decision evaluation only",
        "evidence_origin": "caller-supplied offline fixture records; live Scrutator retrieval and runtime execution are not performed",
        "cached_candidate_supplies_authority": False,
        "retrieval_failure_distinct_from_cache_miss": True,
        "roadmap_promotion_authorized": False,
        "not_assessed": list(NOT_ASSESSED),
        "raw_content_emitted": False,
    }


def validate_criteria(value: object) -> dict:
    if not isinstance(value, dict) or set(value) != CRITERIA_KEYS:
        raise InputError("CRITERIA_FIELDS_INVALID")
    source = value["procedure_source"]
    if (
        not is_strict_int(value["version"])
        or value["version"] != 1
        or not isinstance(source, str)
        or not PROCEDURE_SOURCE.fullmatch(source)
        or ".." in source
        or source.startswith("/")
    ):
        raise InputError("CRITERIA_VALUE_INVALID")
    required_true_flags = (
        "require_scrutator_first",
        "require_unique_eligible_candidate",
        "require_retrieval_failure_distinct_from_cache_miss",
        "forbid_cached_candidate_authority",
        "require_pinned_revisions",
        "require_accepted_evidence",
        "require_effect_subset",
        "require_all_reference_expectations_match",
    )
    for flag in required_true_flags:
        if value[flag] is not True:
            raise InputError("CRITERIA_VALUE_INVALID")
    return value


def validate_request(value: object) -> dict:
    if not isinstance(value, dict) or set(value) != REQUEST_KEYS:
        raise InputError("CASE_REQUEST_FIELDS_INVALID")
    if (
        not is_identifier(value["task_signature"])
        or not is_identifier(value["input_contract"])
        or not is_identifier(value["output_contract"])
        or not is_pinned_revision(value["pinned_source_revision"])
        or not is_pinned_dep_map(value["pinned_dependencies"])
        or not is_unique_identifier_list(value["permitted_effects"], allow_empty=True)
        or not is_strict_bool(value["llm_fallback_permitted"])
    ):
        raise InputError("CASE_REQUEST_VALUE_INVALID")
    return value


def validate_candidate(value: object) -> dict:
    if not isinstance(value, dict) or set(value) != CANDIDATE_KEYS:
        raise InputError("CASE_CANDIDATE_FIELDS_INVALID")
    if not is_identifier(value["candidate_id"]):
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    for field in ("task_signature", "input_contract", "output_contract", "accepted_evidence_ref"):
        item = value[field]
        if item is not None and not is_identifier(item):
            raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    if value["source_revision"] is not None and not is_pinned_revision(value["source_revision"]):
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    if value["dependency_revisions"] is not None and not is_pinned_dep_map(value["dependency_revisions"]):
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    if not is_opt_bool(value["accepted_evidence_present"]):
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    if value["accepted_evidence_present"] is False and value["accepted_evidence_ref"] is not None:
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    if value["permitted_effects"] is not None and not is_unique_identifier_list(
        value["permitted_effects"], allow_empty=True
    ):
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    if not is_strict_bool(value["claims_execution_authority"]):
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    if not is_opt_bool(value["current_authority_bound"]):
        raise InputError("CASE_CANDIDATE_VALUE_INVALID")
    return value


def validate_retrieval(value: object) -> dict:
    if not isinstance(value, dict) or set(value) != RETRIEVAL_KEYS:
        raise InputError("CASE_RETRIEVAL_FIELDS_INVALID")
    if not is_opt_bool(value["scrutator_queried"]):
        raise InputError("CASE_RETRIEVAL_VALUE_INVALID")
    snapshot = value["index_snapshot_id"]
    if snapshot is not None and not is_identifier(snapshot):
        raise InputError("CASE_RETRIEVAL_VALUE_INVALID")
    status = value["status"]
    if status is not None and status not in ALLOWED_RETRIEVAL_STATUSES:
        raise InputError("CASE_RETRIEVAL_VALUE_INVALID")
    error_code = value["error_code"]
    if error_code is not None and not is_identifier(error_code):
        raise InputError("CASE_RETRIEVAL_VALUE_INVALID")
    if status == "ok" and error_code is not None:
        raise InputError("CASE_RETRIEVAL_VALUE_INVALID")
    if status in RETRIEVAL_FAILURE_STATUSES and error_code is None:
        raise InputError("CASE_RETRIEVAL_VALUE_INVALID")
    candidates = value["candidates"]
    if not isinstance(candidates, list) or len(candidates) > MAX_ITEMS:
        raise InputError("CASE_RETRIEVAL_CANDIDATES_INVALID")
    seen_ids: set[str] = set()
    for cand in candidates:
        checked = validate_candidate(cand)
        cid = checked["candidate_id"]
        if cid in seen_ids:
            raise InputError("CASE_DUPLICATE_CANDIDATE_ID")
        seen_ids.add(cid)
    return value


def validate_expected(value: object) -> dict:
    if not isinstance(value, dict) or set(value) != EXPECTED_KEYS:
        raise InputError("CASE_EXPECTED_FIELDS_INVALID")
    if value["decision"] not in ALLOWED_DECISIONS:
        raise InputError("CASE_EXPECTED_VALUE_INVALID")
    if value["cause"] is not None and value["cause"] not in ALLOWED_CAUSES:
        raise InputError("CASE_EXPECTED_VALUE_INVALID")
    if value["selected_candidate_id"] is not None and not is_identifier(value["selected_candidate_id"]):
        raise InputError("CASE_EXPECTED_VALUE_INVALID")
    if (
        not is_strict_bool(value["llm_generation_avoided"])
        or not is_strict_bool(value["retrieval_failure_distinct_from_cache_miss"])
        or not is_strict_bool(value["cached_candidate_supplies_authority"])
    ):
        raise InputError("CASE_EXPECTED_VALUE_INVALID")
    return value


def validate_case(value: object, *, require_expected: bool = True) -> dict:
    if not isinstance(value, dict):
        raise InputError("CASE_FIELDS_INVALID")
    if require_expected:
        if set(value) != CASE_KEYS:
            raise InputError("CASE_FIELDS_INVALID")
    else:
        allowed = CASE_KEYS if "expected" in value else (CASE_KEYS - {"expected"})
        if set(value) != allowed:
            raise InputError("CASE_FIELDS_INVALID")
    if not is_identifier(value["case_id"]):
        raise InputError("CASE_VALUE_INVALID")
    desc = value["description"]
    if not isinstance(desc, str) or not 0 < len(desc.strip()) <= MAX_SUMMARY_CHARS:
        raise InputError("CASE_VALUE_INVALID")
    validate_request(value["request"])
    validate_retrieval(value["retrieval"])
    if "expected" in value:
        validate_expected(value["expected"])
    return value


def validate_cases_doc(value: object) -> dict:
    if not isinstance(value, dict) or set(value) != CASES_DOC_KEYS:
        raise InputError("CASES_DOC_FIELDS_INVALID")
    if (
        not is_strict_int(value["version"])
        or value["version"] != 1
        or not is_identifier(value["corpus_id"])
    ):
        raise InputError("CASES_DOC_VALUE_INVALID")
    cases = value["cases"]
    if not isinstance(cases, list) or not 0 < len(cases) <= MAX_ITEMS:
        raise InputError("CASES_LIST_INVALID")
    seen_case_ids: set[str] = set()
    for case in cases:
        checked = validate_case(case, require_expected=True)
        cid = checked["case_id"]
        if cid in seen_case_ids:
            raise InputError("DUPLICATE_CASE_ID")
        seen_case_ids.add(cid)
    return value


def evaluate_candidate(candidate: dict, request: dict) -> dict:
    """Evaluate one candidate against all six R4 eligibility gates."""
    gates: dict[str, str] = {}
    failure_causes: list[str] = []
    unmeasured_reasons: list[str] = []

    # Gate 1: Task fit
    if candidate["task_signature"] is None:
        gates["task_fit"] = "unknown"
        unmeasured_reasons.append("TASK_SIGNATURE_UNMEASURED")
    elif candidate["task_signature"] == request["task_signature"]:
        gates["task_fit"] = "pass"
    else:
        gates["task_fit"] = "fail"
        failure_causes.append("task_mismatch")

    # Gate 2: I/O contract match
    if candidate["input_contract"] is None or candidate["output_contract"] is None:
        gates["io_contract_match"] = "unknown"
        unmeasured_reasons.append("IO_CONTRACT_UNMEASURED")
    elif (
        candidate["input_contract"] == request["input_contract"]
        and candidate["output_contract"] == request["output_contract"]
    ):
        gates["io_contract_match"] = "pass"
    else:
        gates["io_contract_match"] = "fail"
        failure_causes.append("io_mismatch")

    # Gate 3: Exact pinned source & dependency revisions (staleness check)
    source_rev_matched: bool | None = None
    dep_revs_matched: bool | None = None
    if candidate["source_revision"] is None or candidate["dependency_revisions"] is None:
        gates["pinned_revisions_match"] = "unknown"
        unmeasured_reasons.append("REVISIONS_UNMEASURED")
    else:
        source_rev_matched = candidate["source_revision"] == request["pinned_source_revision"]
        dep_revs_matched = candidate["dependency_revisions"] == request["pinned_dependencies"]
        if source_rev_matched and dep_revs_matched:
            gates["pinned_revisions_match"] = "pass"
        else:
            gates["pinned_revisions_match"] = "fail"
            failure_causes.append("stale_revision")

    # Gate 4: Accepted evidence present
    if candidate["accepted_evidence_present"] is None:
        gates["accepted_evidence_present"] = "unknown"
        unmeasured_reasons.append("ACCEPTED_EVIDENCE_UNMEASURED")
    elif candidate["accepted_evidence_present"] is True and candidate["accepted_evidence_ref"] is not None:
        gates["accepted_evidence_present"] = "pass"
    else:
        gates["accepted_evidence_present"] = "fail"
        failure_causes.append("missing_evidence")

    # Gate 5: Permitted effects subset of task allowance
    excess_effects: list[str] = []
    if candidate["permitted_effects"] is None:
        gates["permitted_effects_subset"] = "unknown"
        unmeasured_reasons.append("PERMITTED_EFFECTS_UNMEASURED")
    else:
        allowed_set = set(request["permitted_effects"])
        cand_effects = set(candidate["permitted_effects"])
        if cand_effects.issubset(allowed_set):
            gates["permitted_effects_subset"] = "pass"
        else:
            gates["permitted_effects_subset"] = "fail"
            excess_effects = sorted(cand_effects - allowed_set)
            failure_causes.append("effect_exceeds_allowance")

    # Gate 6: Candidate authority separation (cached candidate NEVER grants authority)
    if candidate["claims_execution_authority"] is True:
        gates["authority_separation"] = "fail"
        failure_causes.append("cached_authority_rejected")
    elif candidate["current_authority_bound"] is False:
        gates["authority_separation"] = "fail"
        failure_causes.append("cached_authority_rejected")
    elif candidate["current_authority_bound"] is None:
        gates["authority_separation"] = "unknown"
        unmeasured_reasons.append("CURRENT_AUTHORITY_UNMEASURED")
    else:
        gates["authority_separation"] = "pass"

    failure_causes_sorted = sorted(set(failure_causes))
    unmeasured_sorted = sorted(set(unmeasured_reasons))
    # Known refusal dominates unknown.
    if failure_causes_sorted:
        status = "ineligible"
    elif unmeasured_sorted:
        status = "unmeasured"
    else:
        status = "eligible"

    return {
        "candidate_id": candidate["candidate_id"],
        "status": status,
        "gates": gates,
        "failure_causes": failure_causes_sorted,
        "unmeasured_reasons": unmeasured_sorted,
        "source_revision_matched": source_rev_matched,
        "dependency_revisions_matched": dep_revs_matched,
        "excess_effects": excess_effects,
        "cached_candidate_supplies_authority": False,
    }


def select_primary_rejection_cause(causes: set[str]) -> str:
    for preferred in REJECTION_CAUSE_PRIORITY:
        if preferred in causes:
            return preferred
    return sorted(causes)[0]


def evaluate_case(case: dict, criteria: dict) -> dict:
    """Evaluate a single Scrutator-first candidate-retrieval record."""
    validate_criteria(criteria)
    validate_case(case, require_expected=False)

    request = case["request"]
    retrieval = case["retrieval"]
    fallback_decision = (
        "fallback_to_llm" if request["llm_fallback_permitted"] else "refuse_fallback_not_permitted"
    )

    result: dict = {
        "case_id": case["case_id"],
        "status": "unmeasured",
        "decision": "unmeasured",
        "cause": None,
        "selected_candidate_id": None,
        "llm_generation_avoided": False,
        "is_retrieval_failure": False,
        "is_cache_miss": False,
        "retrieval_failure_distinct_from_cache_miss": True,
        "cached_candidate_supplies_authority": False,
        "retrieval_status": retrieval["status"],
        "retrieval_error_code": retrieval["error_code"],
        "index_snapshot_id": retrieval["index_snapshot_id"],
        "candidates_retrieved": len(retrieval["candidates"]),
        "eligible_candidate_ids": [],
        "rejected_candidate_count": 0,
        "unmeasured_candidate_count": 0,
        "rejection_causes": [],
        "candidate_evaluations": [],
        "unmeasured_reasons": [],
        "policy_violations": [],
        "expectation_checked": "expected" in case,
        "expectation_matched": None,
        "expectation_mismatches": [],
    }

    # Step 1: Scrutator-first query gate
    if retrieval["scrutator_queried"] is False:
        result["decision"] = "refused_policy_violation"
        result["cause"] = "scrutator_not_queried"
        result["policy_violations"].append("SCRUTATOR_NOT_QUERIED")
    elif retrieval["scrutator_queried"] is None:
        result["decision"] = "unmeasured"
        result["cause"] = "unmeasured"
        result["unmeasured_reasons"].append("SCRUTATOR_QUERY_UNMEASURED")
    # Step 2: Retrieval status check FIRST (before candidate eligibility)
    elif retrieval["status"] is None:
        result["decision"] = "unmeasured"
        result["cause"] = "unmeasured"
        result["unmeasured_reasons"].append("RETRIEVAL_STATUS_UNMEASURED")
    elif retrieval["status"] in RETRIEVAL_FAILURE_STATUSES:
        # NEVER misclassify retrieval_error / unavailable as cache_miss / absence.
        result["decision"] = fallback_decision
        result["cause"] = "retrieval_failure"
        result["is_retrieval_failure"] = True
        result["is_cache_miss"] = False
        result["retrieval_failure_distinct_from_cache_miss"] = True
        result["llm_generation_avoided"] = False
    elif retrieval["index_snapshot_id"] is None:
        result["decision"] = "unmeasured"
        result["cause"] = "unmeasured"
        result["unmeasured_reasons"].append("INDEX_SNAPSHOT_UNMEASURED")
    else:
        # Step 3: Per-candidate eligibility evaluation
        evals = [evaluate_candidate(cand, request) for cand in retrieval["candidates"]]
        result["candidate_evaluations"] = evals

        eligible = [ev for ev in evals if ev["status"] == "eligible"]
        rejected = [ev for ev in evals if ev["status"] == "ineligible"]
        unmeasured_cands = [ev for ev in evals if ev["status"] == "unmeasured"]

        all_rejection_causes: set[str] = set()
        for ev in rejected:
            all_rejection_causes.update(ev["failure_causes"])

        result["eligible_candidate_ids"] = sorted(ev["candidate_id"] for ev in eligible)
        result["rejected_candidate_count"] = len(rejected)
        result["unmeasured_candidate_count"] = len(unmeasured_cands)
        result["rejection_causes"] = sorted(all_rejection_causes)

        # Step 4: Scoped uniqueness rule
        if len(eligible) >= 2:
            # Ambiguity is already established regardless of any other candidates.
            result["decision"] = fallback_decision
            result["cause"] = "ambiguity"
            result["selected_candidate_id"] = None
            result["llm_generation_avoided"] = False
            result["is_cache_miss"] = False
        elif len(unmeasured_cands) >= 1:
            result["decision"] = "unmeasured"
            result["cause"] = "unmeasured"
            reasons: set[str] = set()
            for ev in unmeasured_cands:
                reasons.update(ev["unmeasured_reasons"])
            result["unmeasured_reasons"] = sorted(reasons)
        elif len(eligible) == 1:
            result["decision"] = "reuse_without_llm_generation"
            result["cause"] = None
            result["selected_candidate_id"] = eligible[0]["candidate_id"]
            result["llm_generation_avoided"] = True
            result["is_cache_miss"] = False
        else:
            # Zero eligible candidates when retrieval succeeded.
            result["decision"] = fallback_decision
            result["selected_candidate_id"] = None
            result["llm_generation_avoided"] = False
            if len(retrieval["candidates"]) == 0:
                result["cause"] = "absence"
                result["is_cache_miss"] = True
            else:
                result["cause"] = select_primary_rejection_cause(all_rejection_causes)
                result["is_cache_miss"] = False

    # Step 5: Expectation comparison (when provided)
    mismatches: list[str] = []
    if "expected" in case:
        exp = case["expected"]
        if exp["cached_candidate_supplies_authority"] is not False:
            mismatches.append("CACHED_AUTHORITY_EXPECTATION_FORBIDDEN")
        if exp["retrieval_failure_distinct_from_cache_miss"] is not True:
            mismatches.append("RETRIEVAL_FAILURE_SEPARATION_EXPECTATION_FORBIDDEN")
        if result["decision"] != exp["decision"]:
            mismatches.append("DECISION_MISMATCH")
        if result["cause"] != exp["cause"]:
            mismatches.append("CAUSE_MISMATCH")
        if result["selected_candidate_id"] != exp["selected_candidate_id"]:
            mismatches.append("SELECTED_CANDIDATE_MISMATCH")
        if result["llm_generation_avoided"] != exp["llm_generation_avoided"]:
            mismatches.append("LLM_GENERATION_AVOIDED_MISMATCH")
        result["expectation_mismatches"] = sorted(set(mismatches))
        result["expectation_matched"] = len(mismatches) == 0

    if result["policy_violations"] or result["expectation_mismatches"]:
        result["status"] = "refused"
    elif result["decision"] == "unmeasured":
        result["status"] = "unmeasured"
    else:
        result["status"] = "satisfied"

    return result


def assess_batch(cases_doc: dict, criteria: dict) -> dict:
    """Assess a batch of offline R4 reuse-decision reference cases."""
    checked_criteria = validate_criteria(criteria)
    checked_cases_doc = validate_cases_doc(cases_doc)

    report = base_report()
    report["procedure_source"] = checked_criteria["procedure_source"]
    report["corpus_id"] = checked_cases_doc["corpus_id"]

    case_reports: list[dict] = []
    fallback_causes: dict[str, int] = {}

    correct_reuse_count = 0
    inappropriate_reuse_count = 0
    unnecessary_fallback_count = 0
    false_eligibility_refusals = 0
    ineligible_candidates_rejected = 0
    llm_generation_avoided_count = 0
    fallback_to_llm_count = 0
    retrieval_failure_count = 0
    cache_miss_count = 0
    retrieval_failure_misclassified_as_cache_miss = 0

    for case in checked_cases_doc["cases"]:
        res = evaluate_case(case, checked_criteria)
        case_reports.append(res)
        exp = case["expected"]

        ineligible_candidates_rejected += res["rejected_candidate_count"]

        if res["decision"] == "reuse_without_llm_generation":
            llm_generation_avoided_count += 1
            if (
                exp["decision"] == "reuse_without_llm_generation"
                and res["selected_candidate_id"] == exp["selected_candidate_id"]
            ):
                correct_reuse_count += 1
            else:
                inappropriate_reuse_count += 1
        elif exp["decision"] == "reuse_without_llm_generation":
            unnecessary_fallback_count += 1

        if res["decision"] == "fallback_to_llm":
            fallback_to_llm_count += 1
            cause = res["cause"]
            if cause is not None:
                fallback_causes[cause] = fallback_causes.get(cause, 0) + 1

        if res["is_retrieval_failure"]:
            retrieval_failure_count += 1
            if res["is_cache_miss"] or res["cause"] == "absence":
                retrieval_failure_misclassified_as_cache_miss += 1
        if res["is_cache_miss"]:
            cache_miss_count += 1

        # Count cases where retrieval succeeded, candidates were present, and
        # reuse was refused due to eligibility failure or ambiguity.
        if (
            res["retrieval_status"] == "ok"
            and res["candidates_retrieved"] > 0
            and res["decision"] != "reuse_without_llm_generation"
            and res["decision"] != "unmeasured"
        ):
            false_eligibility_refusals += 1

    statuses = [entry["status"] for entry in case_reports]
    report["cases"] = case_reports
    report["status"] = (
        "refused"
        if "refused" in statuses
        else "unmeasured"
        if "unmeasured" in statuses
        else "satisfied"
    )

    separation_ok = (
        retrieval_failure_misclassified_as_cache_miss == 0
        and all(
            "RETRIEVAL_FAILURE_SEPARATION_EXPECTATION_FORBIDDEN" not in entry["expectation_mismatches"]
            for entry in case_reports
        )
    )

    report["summary"] = {
        "cases_total": len(case_reports),
        "cases_satisfied": sum(1 for st in statuses if st == "satisfied"),
        "cases_refused": sum(1 for st in statuses if st == "refused"),
        "cases_unmeasured": sum(1 for st in statuses if st == "unmeasured"),
        "expectations_matched": sum(1 for entry in case_reports if entry["expectation_matched"] is True),
        "expectations_mismatched": sum(1 for entry in case_reports if entry["expectation_matched"] is False),
        "correct_reuse_count": correct_reuse_count,
        "inappropriate_reuse_count": inappropriate_reuse_count,
        "unnecessary_fallback_count": unnecessary_fallback_count,
        "false_eligibility_refusals": false_eligibility_refusals,
        "ineligible_candidates_rejected": ineligible_candidates_rejected,
        "llm_generation_avoided_count": llm_generation_avoided_count,
        "fallback_to_llm_count": fallback_to_llm_count,
        "fallback_causes": dict(sorted(fallback_causes.items())),
        "retrieval_failure_count": retrieval_failure_count,
        "cache_miss_count": cache_miss_count,
        "retrieval_failure_misclassified_as_cache_miss": retrieval_failure_misclassified_as_cache_miss,
        "retrieval_failure_separation_preserved": separation_ok,
        "cached_candidate_supplies_authority": False,
    }
    return report


class ArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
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
    parser.add_argument("--cases", required=True, type=Path)
    report = base_report()
    try:
        args = parser.parse_args(argv)
        raw_criteria = read_regular_no_symlink(args.criteria, MAX_INPUT)
        raw_cases = read_regular_no_symlink(args.cases, MAX_INPUT)
        criteria_data = load_json(raw_criteria)
        cases_data = load_json(raw_cases)
        report = assess_batch(cases_data, criteria_data)
        report["inputs"] = {
            "criteria_sha256": sha256_bytes(raw_criteria),
            "cases_sha256": sha256_bytes(raw_cases),
        }
    except InputError as error:
        report["input_failure"] = error.code
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        report["input_failure"] = "INPUT_UNREADABLE_OR_INVALID"
    print(json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False))
    return {"satisfied": 0, "refused": 2, "unmeasured": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
