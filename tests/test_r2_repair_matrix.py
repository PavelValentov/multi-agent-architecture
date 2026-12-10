"""Discriminating controls for the offline R2 repair acceptance-matrix assessor."""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/assess_r2_repair_matrix.py"
EXAMPLES = ROOT / "examples/r2-repair-acceptance"
SOURCE_STATE = ROOT / "docs/progress/r2-deployed-r1-pr302-source-state-2026-12-09.json"
SOURCE_STATE_DFD4A7EF = ROOT / "docs/progress/r1-r2-cycle6-source-state-2026-12-10.json"

SPEC = importlib.util.spec_from_file_location("r2_repair_matrix", SCRIPT)
assessor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assessor)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def complete_control() -> tuple[dict, dict]:
    """Return criteria and a synthetic fully-satisfied component-matrix control."""
    criteria = load_json(EXAMPLES / "criteria.json")
    observation = load_json(EXAMPLES / "muneral-7346b30d-audit.json")
    observation["source_revision"] = "1" * 40
    observation["open_gaps"] = []
    observation["boundaries"]["cancellation_vs_result_write"]["unconditional_status_overwrite_guarded"] = True
    observation["boundaries"]["revocation_and_expiry"]["expiry_rechecked_post_lock"] = True
    observation["boundaries"]["revocation_and_expiry"]["revocation_fresh_reopen_positive_commit"] = True
    observation["boundaries"]["repeated_reconstruction_and_recovery"]["survives_after_revocation"] = True
    observation["boundaries"]["repeated_reconstruction_and_recovery"]["survives_after_expiry"] = True
    return observation, criteria


class R2RepairMatrixTests(unittest.TestCase):
    def setUp(self):
        self.observation, self.criteria = complete_control()

    def test_audited_7346b30d_fixture_matches_expected_verdict_and_source_state(self):
        expected = load_json(EXAMPLES / "expected-7346b30d-verdict.json")
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--criteria",
                str(EXAMPLES / "criteria.json"),
                "--observation",
                str(EXAMPLES / "muneral-7346b30d-audit.json"),
                "--source-state",
                str(SOURCE_STATE),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, expected["exit_code"])
        report = json.loads(proc.stdout)
        self.assertEqual(report["status"], expected["status"])
        self.assertEqual(report["evidence_integrity"]["status"], expected["evidence_integrity_status"])
        self.assertTrue(report["evidence_integrity"]["source_state_checked"])
        self.assertEqual(
            {name: data["status"] for name, data in report["boundaries"].items()},
            expected["boundary_statuses"],
        )
        self.assertEqual(report["summary"], expected["summary"])
        self.assertIn(
            "UNCONDITIONAL_UPDATE_STATUS_UNGUARDED",
            report["boundaries"]["cancellation_vs_result_write"]["refusals"],
        )
        self.assertIn(
            "PRE_LOCK_EXPIRY_CLOCK_SAMPLING",
            report["boundaries"]["revocation_and_expiry"]["refusals"],
        )
        self.assertIn(
            "REVOCATION_REOPEN_POSITIVE_CONTROL_MISSING",
            report["boundaries"]["revocation_and_expiry"]["refusals"],
        )
        self.assertIn(
            "RECONSTRUCTION_REVOCATION_NOT_COVERED",
            report["boundaries"]["repeated_reconstruction_and_recovery"]["refusals"],
        )
        self.assertIn(
            "RECONSTRUCTION_EXPIRY_NOT_COVERED",
            report["boundaries"]["repeated_reconstruction_and_recovery"]["refusals"],
        )
        self.assertFalse(report["raw_content_emitted"])
        self.assertFalse(report["roadmap_promotion_authorized"])
        self.assertEqual(report["integrated_r1_r2_task_path"], "not_assessed")
        self.assertEqual(report["os_db_crash_recovery"], "not_assessed")
        self.assertEqual(report["production_acceptance"], "not_assessed")
        # Summary prose from open_gaps is not echoed verbatim.
        self.assertNotIn("Omitting expectedExecutionEpoch", proc.stdout)

    def test_audited_dfd4a7ef_fixture_satisfies_all_nine_boundaries_without_authorizing_promotion(self):
        expected = load_json(EXAMPLES / "expected-dfd4a7ef-verdict.json")
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--criteria",
                str(EXAMPLES / "criteria.json"),
                "--observation",
                str(EXAMPLES / "muneral-dfd4a7ef-audit.json"),
                "--source-state",
                str(SOURCE_STATE_DFD4A7EF),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, expected["exit_code"])
        report = json.loads(proc.stdout)
        self.assertEqual(report["status"], expected["status"])
        self.assertEqual(report["evidence_integrity"]["status"], expected["evidence_integrity_status"])
        self.assertTrue(report["evidence_integrity"]["source_state_checked"])
        self.assertEqual(
            {name: data["status"] for name, data in report["boundaries"].items()},
            expected["boundary_statuses"],
        )
        self.assertEqual(report["summary"], expected["summary"])
        self.assertIs(report["roadmap_promotion_authorized"], False)
        self.assertEqual(report["roadmap_promotion_authorized"], expected["roadmap_promotion_authorized"])
        self.assertFalse(report["raw_content_emitted"])
        self.assertEqual(report["integrated_r1_r2_task_path"], "not_assessed")
        self.assertEqual(report["os_db_crash_recovery"], "not_assessed")
        self.assertEqual(report["production_acceptance"], "not_assessed")

    def test_synthetic_complete_repair_satisfies_component_matrix_only(self):
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "satisfied")
        self.assertEqual(report["evidence_integrity"]["status"], "satisfied")
        self.assertEqual(report["summary"]["boundaries_satisfied"], 9)
        self.assertEqual(report["summary"]["boundaries_refused"], 0)
        self.assertEqual(report["summary"]["boundaries_unmeasured"], 0)
        self.assertEqual(report["summary"]["open_gap_ids"], [])
        self.assertEqual(report["integrated_r1_r2_task_path"], "not_assessed")
        self.assertEqual(report["os_db_crash_recovery"], "not_assessed")
        self.assertEqual(report["production_acceptance"], "not_assessed")
        self.assertFalse(report["roadmap_promotion_authorized"])

    def test_each_7346b30d_gap_refuses_even_if_open_gaps_is_cleared(self):
        cases = [
            (
                "cancellation_vs_result_write",
                "unconditional_status_overwrite_guarded",
                "UNCONDITIONAL_UPDATE_STATUS_UNGUARDED",
            ),
            (
                "revocation_and_expiry",
                "expiry_rechecked_post_lock",
                "PRE_LOCK_EXPIRY_CLOCK_SAMPLING",
            ),
            (
                "revocation_and_expiry",
                "revocation_fresh_reopen_positive_commit",
                "REVOCATION_REOPEN_POSITIVE_CONTROL_MISSING",
            ),
            (
                "repeated_reconstruction_and_recovery",
                "survives_after_revocation",
                "RECONSTRUCTION_REVOCATION_NOT_COVERED",
            ),
            (
                "repeated_reconstruction_and_recovery",
                "survives_after_expiry",
                "RECONSTRUCTION_EXPIRY_NOT_COVERED",
            ),
        ]
        for boundary, field, code in cases:
            with self.subTest(boundary=boundary, field=field):
                obs = copy.deepcopy(self.observation)
                obs["boundaries"][boundary][field] = False
                report = assessor.assess(obs, self.criteria)
                self.assertEqual(report["status"], "refused")
                self.assertEqual(report["boundaries"][boundary]["status"], "refused")
                self.assertIn(code, report["boundaries"][boundary]["refusals"])

    def test_source_state_cross_check_blocks_dropping_audited_gaps(self):
        source_state = load_json(SOURCE_STATE)
        obs = copy.deepcopy(self.observation)
        obs["source_revision"] = source_state["muneral"]["current_main"]["sha"]
        # All booleans are True and open_gaps is empty, but source_state retains 4 gaps.
        report = assessor.assess(obs, self.criteria, source_state=source_state)
        self.assertEqual(report["status"], "refused")
        self.assertEqual(report["evidence_integrity"]["status"], "refused")
        for gap in source_state["muneral"]["remaining_acceptance_gaps"]:
            self.assertIn(
                f"SOURCE_STATE_GAP_OMITTED:{gap['id']}",
                report["evidence_integrity"]["refusals"],
            )

    def test_source_state_cross_check_detects_revision_ci_and_migration_mismatches(self):
        source_state = load_json(SOURCE_STATE)
        obs = load_json(EXAMPLES / "muneral-7346b30d-audit.json")
        obs["source_revision"] = "a" * 40
        obs["ci_conclusion"] = "failure"
        obs["migration_id"] = "20261209999999_other"
        report = assessor.assess(obs, self.criteria, source_state=source_state)
        self.assertEqual(report["status"], "refused")
        refusals = report["evidence_integrity"]["refusals"]
        self.assertIn("SOURCE_STATE_REVISION_MISMATCH", refusals)
        self.assertIn("SOURCE_STATE_CI_CONCLUSION_MISMATCH", refusals)
        self.assertIn("SOURCE_STATE_MIGRATION_MISMATCH", refusals)

    def test_open_gap_refuses_boundary_even_when_booleans_are_true(self):
        self.observation["open_gaps"] = [
            {
                "id": "r2-gap-custom-boundary",
                "boundary": "contract_aba_monotonic",
                "summary": "Unverified edge case retained by audit.",
            }
        ]
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertEqual(report["boundaries"]["contract_aba_monotonic"]["status"], "refused")
        self.assertIn(
            "OPEN_AUDIT_GAP:r2-gap-custom-boundary",
            report["boundaries"]["contract_aba_monotonic"]["refusals"],
        )

    def test_known_refusal_dominates_unmeasured(self):
        self.observation["boundaries"]["revocation_and_expiry"]["expiry_rechecked_post_lock"] = False
        self.observation["boundaries"]["repeated_reconstruction_and_recovery"]["survives_after_expiry"] = None
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertEqual(report["boundaries"]["revocation_and_expiry"]["status"], "refused")
        self.assertEqual(report["boundaries"]["repeated_reconstruction_and_recovery"]["status"], "unmeasured")
        self.assertEqual(report["summary"]["boundaries_refused"], 1)
        self.assertEqual(report["summary"]["boundaries_unmeasured"], 1)

    def test_missing_observation_without_refusal_stays_unmeasured(self):
        self.observation["boundaries"]["repeated_reconstruction_and_recovery"]["survives_after_expiry"] = None
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "unmeasured")
        self.assertEqual(
            report["boundaries"]["repeated_reconstruction_and_recovery"]["unmeasured"],
            ["RECONSTRUCTION_EXPIRY_UNMEASURED"],
        )

    def test_overclaiming_crash_recovery_from_object_recreation_refuses(self):
        self.observation["boundaries"]["repeated_reconstruction_and_recovery"][
            "claims_os_or_db_crash_recovery_from_object_recreation"
        ] = True
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn(
            "OVERCLAIMED_CRASH_RECOVERY_SCOPE",
            report["boundaries"]["repeated_reconstruction_and_recovery"]["refusals"],
        )

    def test_missing_cancellation_projection_and_low_reconstruction_cycles_refuse(self):
        self.observation["boundaries"]["recorder_failure"]["covered_projections"] = [
            "in_progress",
            "todo",
            "review",
        ]
        self.observation["boundaries"]["repeated_reconstruction_and_recovery"][
            "reconstruction_cycles_observed"
        ] = 1
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn(
            "MISSING_CANCELLATION_PROJECTION:blocked",
            report["boundaries"]["recorder_failure"]["refusals"],
        )
        self.assertIn(
            "INSUFFICIENT_RECONSTRUCTION_CYCLES",
            report["boundaries"]["repeated_reconstruction_and_recovery"]["refusals"],
        )

    def test_aba_replay_and_harness_controls_refuse_regressions(self):
        self.observation["postgresql_isolated_harness"] = False
        self.observation["boundaries"]["contract_aba_monotonic"]["monotonic_epoch_advances_on_aba"] = False
        self.observation["boundaries"]["exact_retry_and_collision"][
            "exact_replay_after_invalidation_returns_original_receipt"
        ] = False
        self.observation["boundaries"]["exact_retry_and_collision"][
            "altered_payload_typed_collision"
        ] = False
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn("NOT_ISOLATED_POSTGRESQL_HARNESS", report["evidence_integrity"]["refusals"])
        self.assertIn("ABA_EPOCH_NOT_MONOTONIC", report["boundaries"]["contract_aba_monotonic"]["refusals"])
        self.assertIn(
            "EXACT_REPLAY_BROKEN_AFTER_INVALIDATION",
            report["boundaries"]["exact_retry_and_collision"]["refusals"],
        )
        self.assertIn(
            "ALTERED_PAYLOAD_COLLISION_NOT_TYPED",
            report["boundaries"]["exact_retry_and_collision"]["refusals"],
        )

    def test_pinned_expected_source_revision_detects_mismatch(self):
        self.criteria["expected_source_revision"] = "2" * 40
        report = assessor.assess(self.observation, self.criteria)
        self.assertEqual(report["status"], "refused")
        self.assertIn("SOURCE_REVISION_MISMATCH", report["evidence_integrity"]["refusals"])

    def test_strict_type_and_schema_validation_rejects_malformed_inputs(self):
        bad_bool_as_int = copy.deepcopy(self.observation)
        bad_bool_as_int["boundaries"]["repeated_reconstruction_and_recovery"][
            "reconstruction_cycles_observed"
        ] = True
        with self.assertRaises(assessor.InputError) as ctx:
            assessor.assess(bad_bool_as_int, self.criteria)
        self.assertEqual(ctx.exception.code, "OBSERVATION_VALUE_INVALID")

        bad_extra_field = copy.deepcopy(self.observation)
        bad_extra_field["boundaries"]["cancel_then_reopen"]["extra"] = True
        with self.assertRaises(assessor.InputError) as ctx:
            assessor.assess(bad_extra_field, self.criteria)
        self.assertEqual(ctx.exception.code, "OBSERVATION_FIELDS_INVALID")

        bad_gap_boundary = copy.deepcopy(self.observation)
        bad_gap_boundary["open_gaps"] = [
            {"id": "gap-1", "boundary": "nonexistent_boundary", "summary": "bad"}
        ]
        with self.assertRaises(assessor.InputError) as ctx:
            assessor.assess(bad_gap_boundary, self.criteria)
        self.assertEqual(ctx.exception.code, "OBSERVATION_OPEN_GAPS_INVALID")

        bad_criteria = copy.deepcopy(self.criteria)
        bad_criteria["matrix_source"] = "../outside.md"
        with self.assertRaises(assessor.InputError) as ctx:
            assessor.assess(self.observation, bad_criteria)
        self.assertEqual(ctx.exception.code, "CRITERIA_VALUE_INVALID")

    def test_cli_returns_zero_on_complete_control_and_three_on_unmeasured_or_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            obs_ok = root / "ok.json"
            obs_ok.write_text(json.dumps(self.observation), encoding="utf-8")
            proc_ok = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(obs_ok),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_ok.returncode, 0)
            self.assertEqual(json.loads(proc_ok.stdout)["status"], "satisfied")

            obs_unm = copy.deepcopy(self.observation)
            obs_unm["migration_id"] = None
            obs_unm_path = root / "unmeasured.json"
            obs_unm_path.write_text(json.dumps(obs_unm), encoding="utf-8")
            proc_unm = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(obs_unm_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_unm.returncode, 3)
            self.assertEqual(json.loads(proc_unm.stdout)["status"], "unmeasured")

            dup_path = root / "dup.json"
            dup_path.write_text('{"version": 1, "version": 1}', encoding="utf-8")
            proc_dup = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(dup_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_dup.returncode, 3)
            self.assertEqual(json.loads(proc_dup.stdout)["input_failure"], "DUPLICATE_REPORT_KEY")

            symlink_path = root / "obs-link.json"
            symlink_path.symlink_to(obs_ok)
            proc_link = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--criteria",
                    str(EXAMPLES / "criteria.json"),
                    "--observation",
                    str(symlink_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_link.returncode, 3)
            self.assertEqual(json.loads(proc_link.stdout)["input_failure"], "SYMLINK_OR_UNREADABLE_INPUT")


if __name__ == "__main__":
    unittest.main()
