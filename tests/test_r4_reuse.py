"""Discriminating unit tests for the offline R4 Scrutator-first reuse evaluator."""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/assess_r4_reuse.py"
EXAMPLES = ROOT / "examples/r4-reuse-decision"
CRITERIA_PATH = EXAMPLES / "criteria.json"
CASES_PATH = EXAMPLES / "reference-cases.json"

SPEC = importlib.util.spec_from_file_location("assess_r4_reuse", SCRIPT)
evaluator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evaluator)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def make_candidate(candidate_id: str = "cand-1", **overrides) -> dict:
    base = {
        "candidate_id": candidate_id,
        "task_signature": "task.cited-read-only-assessment.v1",
        "input_contract": "contract.pinned-source-bundle.v1",
        "output_contract": "contract.cited-assessment-json.v1",
        "source_revision": "54c0a2279304f9f388aab80b309ee5df1162b330",
        "dependency_revisions": {
            "knowledge-contract-core": "54c0a2279304f9f388aab80b309ee5df1162b330",
        },
        "accepted_evidence_present": True,
        "accepted_evidence_ref": "evidence/accepted/ev-001",
        "permitted_effects": ["read_source"],
        "claims_execution_authority": False,
        "current_authority_bound": True,
    }
    base.update(overrides)
    return base


def make_case(
    case_id: str = "case-1",
    *,
    candidates=None,
    request_overrides=None,
    retrieval_overrides=None,
    expected_overrides=None,
    include_expected: bool = True,
) -> dict:
    request = {
        "task_signature": "task.cited-read-only-assessment.v1",
        "input_contract": "contract.pinned-source-bundle.v1",
        "output_contract": "contract.cited-assessment-json.v1",
        "pinned_source_revision": "54c0a2279304f9f388aab80b309ee5df1162b330",
        "pinned_dependencies": {
            "knowledge-contract-core": "54c0a2279304f9f388aab80b309ee5df1162b330",
        },
        "permitted_effects": ["read_source", "write_evidence_sink"],
        "llm_fallback_permitted": True,
    }
    if request_overrides:
        request.update(request_overrides)

    retrieval = {
        "scrutator_queried": True,
        "index_snapshot_id": "scrutator-snap-001",
        "status": "ok",
        "error_code": None,
        "candidates": [make_candidate()] if candidates is None else candidates,
    }
    if retrieval_overrides:
        retrieval.update(retrieval_overrides)

    case = {
        "case_id": case_id,
        "description": "Synthetic test case description that must not be echoed.",
        "request": request,
        "retrieval": retrieval,
    }
    if include_expected:
        expected = {
            "decision": "reuse_without_llm_generation",
            "cause": None,
            "selected_candidate_id": "cand-1",
            "llm_generation_avoided": True,
            "retrieval_failure_distinct_from_cache_miss": True,
            "cached_candidate_supplies_authority": False,
        }
        if expected_overrides:
            expected.update(expected_overrides)
        case["expected"] = expected
    return case


class R4ReuseEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.criteria = load_json(CRITERIA_PATH)
        self.reference_cases = load_json(CASES_PATH)

    def test_cli_reference_cases_succeed_with_expected_metrics_and_scope_limits(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--criteria",
                str(CRITERIA_PATH),
                "--cases",
                str(CASES_PATH),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["status"], "satisfied")
        self.assertEqual(report["check"], "r4-reuse-decision-evaluator")
        self.assertEqual(report["corpus_id"], "r4-reuse-decision-reference-v1")
        self.assertIs(report["roadmap_promotion_authorized"], False)
        self.assertIs(report["cached_candidate_supplies_authority"], False)
        self.assertIs(report["retrieval_failure_distinct_from_cache_miss"], True)
        self.assertIs(report["raw_content_emitted"], False)
        self.assertEqual(
            report["not_assessed"],
            [
                "live_scrutator_retrieval",
                "comparative_900_trial_workload",
                "production_adoption",
            ],
        )
        self.assertEqual(len(report["inputs"]["criteria_sha256"]), 64)
        self.assertEqual(len(report["inputs"]["cases_sha256"]), 64)

        summary = report["summary"]
        self.assertEqual(summary["cases_total"], 13)
        self.assertEqual(summary["cases_satisfied"], 13)
        self.assertEqual(summary["cases_refused"], 0)
        self.assertEqual(summary["cases_unmeasured"], 0)
        self.assertEqual(summary["expectations_matched"], 13)
        self.assertEqual(summary["expectations_mismatched"], 0)
        self.assertEqual(summary["correct_reuse_count"], 2)
        self.assertEqual(summary["inappropriate_reuse_count"], 0)
        self.assertEqual(summary["unnecessary_fallback_count"], 0)
        self.assertEqual(summary["llm_generation_avoided_count"], 2)
        self.assertEqual(summary["fallback_to_llm_count"], 11)
        self.assertEqual(summary["false_eligibility_refusals"], 8)
        self.assertEqual(summary["retrieval_failure_count"], 2)
        self.assertEqual(summary["cache_miss_count"], 1)
        self.assertEqual(summary["retrieval_failure_misclassified_as_cache_miss"], 0)
        self.assertIs(summary["retrieval_failure_separation_preserved"], True)
        self.assertIs(summary["cached_candidate_supplies_authority"], False)
        self.assertEqual(
            summary["fallback_causes"],
            {
                "absence": 1,
                "ambiguity": 1,
                "cached_authority_rejected": 1,
                "effect_exceeds_allowance": 1,
                "io_mismatch": 1,
                "missing_evidence": 1,
                "retrieval_failure": 2,
                "stale_revision": 2,
                "task_mismatch": 1,
            },
        )
        # Case descriptions are redacted and never echoed verbatim.
        self.assertNotIn("Single Scrutator candidate satisfies", proc.stdout)

    def test_retrieval_status_checked_first_even_with_empty_or_attached_candidates(self):
        for status, err in (
            ("retrieval_error", "SCRUTATOR_TIMEOUT"),
            ("unavailable", "SCRUTATOR_DOWN"),
        ):
            with self.subTest(status=status):
                # Even if an apparently eligible candidate is attached, failed retrieval must not reuse.
                case = make_case(
                    candidates=[make_candidate("cand-attached")],
                    retrieval_overrides={
                        "status": status,
                        "error_code": err,
                        "index_snapshot_id": None,
                    },
                    include_expected=False,
                )
                res = evaluator.evaluate_case(case, self.criteria)
                self.assertEqual(res["decision"], "fallback_to_llm")
                self.assertEqual(res["cause"], "retrieval_failure")
                self.assertIs(res["is_retrieval_failure"], True)
                self.assertIs(res["is_cache_miss"], False)
                self.assertIs(res["retrieval_failure_distinct_from_cache_miss"], True)
                self.assertIs(res["llm_generation_avoided"], False)
                self.assertIsNone(res["selected_candidate_id"])
                self.assertEqual(res["candidate_evaluations"], [])

    def test_scoped_uniqueness_ambiguity_and_absence(self):
        # 0 candidates on status=ok -> absence (true cache miss)
        absent_case = make_case(candidates=[], include_expected=False)
        res_abs = evaluator.evaluate_case(absent_case, self.criteria)
        self.assertEqual(res_abs["decision"], "fallback_to_llm")
        self.assertEqual(res_abs["cause"], "absence")
        self.assertIs(res_abs["is_cache_miss"], True)
        self.assertIs(res_abs["is_retrieval_failure"], False)
        self.assertIs(res_abs["llm_generation_avoided"], False)

        # 2 eligible candidates -> ambiguity (never silent arbitrary pick)
        ambig_case = make_case(
            candidates=[make_candidate("cand-a"), make_candidate("cand-b")],
            include_expected=False,
        )
        res_amb = evaluator.evaluate_case(ambig_case, self.criteria)
        self.assertEqual(res_amb["decision"], "fallback_to_llm")
        self.assertEqual(res_amb["cause"], "ambiguity")
        self.assertIsNone(res_amb["selected_candidate_id"])
        self.assertEqual(res_amb["eligible_candidate_ids"], ["cand-a", "cand-b"])
        self.assertIs(res_amb["llm_generation_avoided"], False)

        # 2 eligible + 1 unmeasured still proves ambiguity
        ambig_plus_unm = make_case(
            candidates=[
                make_candidate("cand-a"),
                make_candidate("cand-b"),
                make_candidate("cand-c", accepted_evidence_present=None, accepted_evidence_ref=None),
            ],
            include_expected=False,
        )
        res_amb2 = evaluator.evaluate_case(ambig_plus_unm, self.criteria)
        self.assertEqual(res_amb2["decision"], "fallback_to_llm")
        self.assertEqual(res_amb2["cause"], "ambiguity")

        # 1 eligible + 1 unmeasured cannot prove uniqueness -> unmeasured
        one_elig_one_unm = make_case(
            candidates=[
                make_candidate("cand-a"),
                make_candidate("cand-b", current_authority_bound=None),
            ],
            include_expected=False,
        )
        res_unm = evaluator.evaluate_case(one_elig_one_unm, self.criteria)
        self.assertEqual(res_unm["decision"], "unmeasured")
        self.assertEqual(res_unm["status"], "unmeasured")
        self.assertIn("CURRENT_AUTHORITY_UNMEASURED", res_unm["unmeasured_reasons"])

    def test_every_per_candidate_eligibility_gate_rejects_ineligible_candidates(self):
        scenarios = [
            ("task_mismatch", {"task_signature": "task.other.v1"}, "task_fit"),
            ("io_mismatch", {"input_contract": "contract.other-in.v1"}, "io_contract_match"),
            ("io_mismatch", {"output_contract": "contract.other-out.v1"}, "io_contract_match"),
            ("stale_revision", {"source_revision": "9" * 40}, "pinned_revisions_match"),
            (
                "stale_revision",
                {"dependency_revisions": {"knowledge-contract-core": "8" * 40}},
                "pinned_revisions_match",
            ),
            (
                "stale_revision",
                {"dependency_revisions": {}},
                "pinned_revisions_match",
            ),
            (
                "stale_revision",
                {
                    "dependency_revisions": {
                        "knowledge-contract-core": "54c0a2279304f9f388aab80b309ee5df1162b330",
                        "extra-unpinned-dep": "7" * 40,
                    }
                },
                "pinned_revisions_match",
            ),
            (
                "missing_evidence",
                {"accepted_evidence_present": False, "accepted_evidence_ref": None},
                "accepted_evidence_present",
            ),
            (
                "missing_evidence",
                {"accepted_evidence_present": True, "accepted_evidence_ref": None},
                "accepted_evidence_present",
            ),
            (
                "effect_exceeds_allowance",
                {"permitted_effects": ["read_source", "mutate_state"]},
                "permitted_effects_subset",
            ),
            (
                "cached_authority_rejected",
                {"claims_execution_authority": True, "current_authority_bound": True},
                "authority_separation",
            ),
            (
                "cached_authority_rejected",
                {"claims_execution_authority": True, "current_authority_bound": None},
                "authority_separation",
            ),
            (
                "cached_authority_rejected",
                {"claims_execution_authority": False, "current_authority_bound": False},
                "authority_separation",
            ),
        ]
        for expected_cause, overrides, failed_gate in scenarios:
            with self.subTest(expected_cause=expected_cause, overrides=overrides):
                case = make_case(
                    candidates=[make_candidate("cand-neg", **overrides)],
                    include_expected=False,
                )
                res = evaluator.evaluate_case(case, self.criteria)
                self.assertEqual(res["decision"], "fallback_to_llm")
                self.assertEqual(res["cause"], expected_cause)
                self.assertIsNone(res["selected_candidate_id"])
                self.assertIs(res["llm_generation_avoided"], False)
                self.assertIs(res["cached_candidate_supplies_authority"], False)
                self.assertEqual(res["candidate_evaluations"][0]["gates"][failed_gate], "fail")
                self.assertEqual(res["candidate_evaluations"][0]["status"], "ineligible")

    def test_multi_cause_priority_and_retention_of_all_rejection_causes(self):
        cand = make_candidate(
            "cand-multi-fail",
            task_signature="task.wrong.v1",
            source_revision="0" * 40,
            permitted_effects=["read_source", "write_source"],
            claims_execution_authority=True,
        )
        res = evaluator.evaluate_case(make_case(candidates=[cand], include_expected=False), self.criteria)
        self.assertEqual(res["cause"], "cached_authority_rejected")
        self.assertEqual(
            res["rejection_causes"],
            [
                "cached_authority_rejected",
                "effect_exceeds_allowance",
                "stale_revision",
                "task_mismatch",
            ],
        )

    def test_llm_fallback_not_permitted_refuses_fallback_but_still_allows_unique_reuse(self):
        # Fallback needed when llm_fallback_permitted is False
        no_fb = make_case(
            candidates=[],
            request_overrides={"llm_fallback_permitted": False},
            include_expected=False,
        )
        res_no_fb = evaluator.evaluate_case(no_fb, self.criteria)
        self.assertEqual(res_no_fb["decision"], "refuse_fallback_not_permitted")
        self.assertEqual(res_no_fb["cause"], "absence")
        self.assertIs(res_no_fb["llm_generation_avoided"], False)

        # Unique eligible reuse still succeeds when llm_fallback_permitted is False
        reuse_ok = make_case(
            candidates=[make_candidate("cand-only")],
            request_overrides={"llm_fallback_permitted": False},
            include_expected=False,
        )
        res_ok = evaluator.evaluate_case(reuse_ok, self.criteria)
        self.assertEqual(res_ok["decision"], "reuse_without_llm_generation")
        self.assertEqual(res_ok["selected_candidate_id"], "cand-only")
        self.assertIs(res_ok["llm_generation_avoided"], True)

    def test_skipping_scrutator_query_triggers_policy_violation_refusal(self):
        skipped = make_case(
            retrieval_overrides={"scrutator_queried": False},
            expected_overrides={
                "decision": "refused_policy_violation",
                "cause": "scrutator_not_queried",
                "selected_candidate_id": None,
                "llm_generation_avoided": False,
            },
        )
        report = evaluator.assess_batch(
            {"version": 1, "corpus_id": "test-skip", "cases": [skipped]},
            self.criteria,
        )
        self.assertEqual(report["status"], "refused")
        self.assertIn("SCRUTATOR_NOT_QUERIED", report["cases"][0]["policy_violations"])

    def test_negative_controls_for_policy_and_expectation_mismatches_return_refused(self):
        # 1. Attempting to classify retrieval_error as absence / cache_miss
        misclassified_retrieval = make_case(
            case_id="neg-misclassify-retrieval",
            candidates=[],
            retrieval_overrides={
                "status": "retrieval_error",
                "error_code": "SCRUTATOR_503",
                "index_snapshot_id": None,
            },
            expected_overrides={
                "decision": "fallback_to_llm",
                "cause": "absence",
                "selected_candidate_id": None,
                "llm_generation_avoided": False,
                "retrieval_failure_distinct_from_cache_miss": False,
            },
        )
        rep1 = evaluator.assess_batch(
            {"version": 1, "corpus_id": "neg-1", "cases": [misclassified_retrieval]},
            self.criteria,
        )
        self.assertEqual(rep1["status"], "refused")
        self.assertIn("CAUSE_MISMATCH", rep1["cases"][0]["expectation_mismatches"])
        self.assertIn(
            "RETRIEVAL_FAILURE_SEPARATION_EXPECTATION_FORBIDDEN",
            rep1["cases"][0]["expectation_mismatches"],
        )
        self.assertIs(rep1["summary"]["retrieval_failure_separation_preserved"], False)

        # 2. Expecting cached_candidate_supplies_authority: true is always refused
        bad_auth_expectation = make_case(
            case_id="neg-cached-auth-exp",
            expected_overrides={"cached_candidate_supplies_authority": True},
        )
        rep2 = evaluator.assess_batch(
            {"version": 1, "corpus_id": "neg-2", "cases": [bad_auth_expectation]},
            self.criteria,
        )
        self.assertEqual(rep2["status"], "refused")
        self.assertIn(
            "CACHED_AUTHORITY_EXPECTATION_FORBIDDEN",
            rep2["cases"][0]["expectation_mismatches"],
        )
        self.assertIs(rep2["cached_candidate_supplies_authority"], False)

        # 3. Unsafe reuse expectation mismatch vs unnecessary fallback tracked separately
        unexpected_reuse = make_case(
            case_id="neg-unexpected-reuse",
            expected_overrides={
                "decision": "fallback_to_llm",
                "cause": "absence",
                "selected_candidate_id": None,
                "llm_generation_avoided": False,
            },
        )
        rep3 = evaluator.assess_batch(
            {"version": 1, "corpus_id": "neg-3", "cases": [unexpected_reuse]},
            self.criteria,
        )
        self.assertEqual(rep3["status"], "refused")
        self.assertEqual(rep3["summary"]["inappropriate_reuse_count"], 1)
        self.assertEqual(rep3["summary"]["unnecessary_fallback_count"], 0)

    def test_known_refusal_dominates_unmeasured_in_batch(self):
        unmeasured_case = make_case(
            case_id="unm-1",
            candidates=[make_candidate("cand-u", accepted_evidence_present=None, accepted_evidence_ref=None)],
            expected_overrides={
                "decision": "unmeasured",
                "cause": "unmeasured",
                "selected_candidate_id": None,
                "llm_generation_avoided": False,
            },
        )
        refused_case = make_case(
            case_id="ref-1",
            expected_overrides={"cached_candidate_supplies_authority": True},
        )
        rep = evaluator.assess_batch(
            {"version": 1, "corpus_id": "dom-1", "cases": [unmeasured_case, refused_case]},
            self.criteria,
        )
        self.assertEqual(rep["status"], "refused")
        self.assertEqual(rep["summary"]["cases_unmeasured"], 1)
        self.assertEqual(rep["summary"]["cases_refused"], 1)

    def test_unmeasured_observations_yield_unmeasured_status_and_exit_3(self):
        unmeasured_cases = [
            make_case(
                case_id="unm-retrieval-status",
                candidates=[],
                retrieval_overrides={"status": None, "index_snapshot_id": None},
                expected_overrides={
                    "decision": "unmeasured",
                    "cause": "unmeasured",
                    "selected_candidate_id": None,
                    "llm_generation_avoided": False,
                },
            ),
            make_case(
                case_id="unm-snapshot-missing",
                candidates=[],
                retrieval_overrides={"status": "ok", "index_snapshot_id": None},
                expected_overrides={
                    "decision": "unmeasured",
                    "cause": "unmeasured",
                    "selected_candidate_id": None,
                    "llm_generation_avoided": False,
                },
            ),
        ]
        doc = {"version": 1, "corpus_id": "unmeasured-corpus", "cases": unmeasured_cases}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unm.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--criteria", str(CRITERIA_PATH), "--cases", str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 3)
            report = json.loads(proc.stdout)
            self.assertEqual(report["status"], "unmeasured")
            self.assertEqual(report["summary"]["cases_unmeasured"], 2)

    def test_cli_exit_2_on_policy_mismatch(self):
        bad_doc = copy.deepcopy(self.reference_cases)
        bad_doc["cases"][0]["expected"]["selected_candidate_id"] = "cand-wrong-id"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mismatch.json"
            path.write_text(json.dumps(bad_doc), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--criteria", str(CRITERIA_PATH), "--cases", str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)
            report = json.loads(proc.stdout)
            self.assertEqual(report["status"], "refused")
            self.assertIn("SELECTED_CANDIDATE_MISMATCH", report["cases"][0]["expectation_mismatches"])

    def test_strict_validation_rejects_malformed_types_and_tampered_criteria(self):
        # bool as int for version
        bad_ver = copy.deepcopy(self.criteria)
        bad_ver["version"] = True
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(self.reference_cases, bad_ver)
        self.assertEqual(ctx.exception.code, "CRITERIA_VALUE_INVALID")

        # weakening criteria policy boolean
        weak_crit = copy.deepcopy(self.criteria)
        weak_crit["forbid_cached_candidate_authority"] = False
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(self.reference_cases, weak_crit)
        self.assertEqual(ctx.exception.code, "CRITERIA_VALUE_INVALID")

        # path traversal in procedure_source
        trav_crit = copy.deepcopy(self.criteria)
        trav_crit["procedure_source"] = "../outside.md"
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(self.reference_cases, trav_crit)
        self.assertEqual(ctx.exception.code, "CRITERIA_VALUE_INVALID")

        # extra field in candidate
        extra_cand = copy.deepcopy(self.reference_cases)
        extra_cand["cases"][0]["retrieval"]["candidates"][0]["extra"] = True
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(extra_cand, self.criteria)
        self.assertEqual(ctx.exception.code, "CASE_CANDIDATE_FIELDS_INVALID")

        # int instead of bool in request
        bad_bool = copy.deepcopy(self.reference_cases)
        bad_bool["cases"][0]["request"]["llm_fallback_permitted"] = 1
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(bad_bool, self.criteria)
        self.assertEqual(ctx.exception.code, "CASE_REQUEST_VALUE_INVALID")

        # contradictory retrieval status=ok with error_code
        bad_ret = copy.deepcopy(self.reference_cases)
        bad_ret["cases"][0]["retrieval"]["error_code"] = "UNEXPECTED_ERR"
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(bad_ret, self.criteria)
        self.assertEqual(ctx.exception.code, "CASE_RETRIEVAL_VALUE_INVALID")

        # retrieval_error missing error_code
        missing_err = copy.deepcopy(self.reference_cases)
        missing_err["cases"][0]["retrieval"]["status"] = "retrieval_error"
        missing_err["cases"][0]["retrieval"]["error_code"] = None
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(missing_err, self.criteria)
        self.assertEqual(ctx.exception.code, "CASE_RETRIEVAL_VALUE_INVALID")

        # contradictory accepted_evidence_present=False with non-null ref
        bad_ev = copy.deepcopy(self.reference_cases)
        bad_ev["cases"][0]["retrieval"]["candidates"][0]["accepted_evidence_present"] = False
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(bad_ev, self.criteria)
        self.assertEqual(ctx.exception.code, "CASE_CANDIDATE_VALUE_INVALID")

        # duplicate case_id
        dup_case = copy.deepcopy(self.reference_cases)
        dup_case["cases"].append(copy.deepcopy(dup_case["cases"][0]))
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(dup_case, self.criteria)
        self.assertEqual(ctx.exception.code, "DUPLICATE_CASE_ID")

        # duplicate candidate_id
        dup_cand = copy.deepcopy(self.reference_cases)
        c0 = dup_cand["cases"][0]["retrieval"]["candidates"][0]
        dup_cand["cases"][0]["retrieval"]["candidates"].append(copy.deepcopy(c0))
        with self.assertRaises(evaluator.InputError) as ctx:
            evaluator.assess_batch(dup_cand, self.criteria)
        self.assertEqual(ctx.exception.code, "CASE_DUPLICATE_CANDIDATE_ID")

    def test_cli_rejects_duplicate_keys_nonfinite_symlinks_and_bad_invocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            # Duplicate JSON key
            dup_path = root / "dup.json"
            dup_path.write_text('{"version": 1, "version": 1}', encoding="utf-8")
            proc_dup = subprocess.run(
                [sys.executable, str(SCRIPT), "--criteria", str(CRITERIA_PATH), "--cases", str(dup_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_dup.returncode, 3)
            self.assertEqual(json.loads(proc_dup.stdout)["input_failure"], "DUPLICATE_JSON_KEY")

            # Nonfinite JSON value (NaN)
            nan_path = root / "nan.json"
            nan_path.write_text('{"version": NaN}', encoding="utf-8")
            proc_nan = subprocess.run(
                [sys.executable, str(SCRIPT), "--criteria", str(CRITERIA_PATH), "--cases", str(nan_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_nan.returncode, 3)
            self.assertEqual(json.loads(proc_nan.stdout)["input_failure"], "NONFINITE_JSON_VALUE")

            # Symlink input rejected
            symlink_cases = root / "cases-link.json"
            symlink_cases.symlink_to(CASES_PATH)
            proc_link = subprocess.run(
                [sys.executable, str(SCRIPT), "--criteria", str(CRITERIA_PATH), "--cases", str(symlink_cases)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_link.returncode, 3)
            self.assertEqual(json.loads(proc_link.stdout)["input_failure"], "SYMLINK_OR_UNREADABLE_INPUT")

            # Symlink criteria rejected
            symlink_crit = root / "crit-link.json"
            symlink_crit.symlink_to(CRITERIA_PATH)
            proc_crit_link = subprocess.run(
                [sys.executable, str(SCRIPT), "--criteria", str(symlink_crit), "--cases", str(CASES_PATH)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_crit_link.returncode, 3)
            self.assertEqual(json.loads(proc_crit_link.stdout)["input_failure"], "SYMLINK_OR_UNREADABLE_INPUT")

            # Invalid CLI invocation
            proc_inv = subprocess.run(
                [sys.executable, str(SCRIPT)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_inv.returncode, 3)
            self.assertEqual(json.loads(proc_inv.stdout)["input_failure"], "INVOCATION_INVALID")


if __name__ == "__main__":
    unittest.main()
