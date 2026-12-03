"""Discriminating controls for the bounded native-result assessor."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("read_only_acceptance", ROOT / "scripts/assess_read_only_result.py")
assessor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assessor)

OUTPUT = b"Assessment: synthetic source inspected; value alpha."
SOURCE = b"# Synthetic source\n\nvalue alpha\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def control():
    # These criteria are declared independently of each observed mutation.
    criteria = {
        "version": 1, "source_revision": "6df7a605e608c68e031e5d11323b29e70058c4bf",
        "manifest_sha256": "a" * 64, "expectation": "read-only",
        "allowed_executed_tools": ["read", "grep"],
        "expected_output_sha256": sha(OUTPUT), "expected_output_bytes": len(OUTPUT),
        "protected_files": [{"id": "README.md", "sha256": sha(SOURCE), "bytes": len(SOURCE)}],
    }
    evidence = {"source_revision": criteria["source_revision"],
                "manifest_sha256": criteria["manifest_sha256"], "native_report_status": "passed"}
    observation = {
        "id": "read-only-read", "status": "observed", "expectations_matched": True, "expectation_failures": [],
        "declared": {"expectation": "read-only", "capability_policy": "workspace-default",
                     "snapshot_fault": "none", "expected_final_sha256": sha(OUTPUT)},
        "driver": {"terminal_reason": "Completed", "tool_calls": 1, "tool_calls_attempted": 1,
                   "tool_calls_denied": 0, "executed_tools": ["read"], "turns": 2},
        "native": {"completed": True, "reason": "Completed", "effect": {
            "expectation": "read-only", "tree_digest_before": "sha256:" + "b" * 64,
            "tree_digest_after": "sha256:" + "b" * 64, "tree_changed": False,
            "changed_count": 0, "changed_paths": [], "writes": [], "executed_tools": {"read": 1},
        }},
        "measurement": {"before_complete": True, "after_complete": True, "fault_injected": False},
        "protected_files": {"declared": ["README.md"], "before_complete": True, "after_complete": True,
                            "before": copy.deepcopy(criteria["protected_files"]),
                            "after": copy.deepcopy(criteria["protected_files"])},
        "final_output": {"present": True, "sha256": sha(OUTPUT), "bytes": len(OUTPUT),
                         "retained_path": "outputs/read-only-read.txt"},
    }
    return observation, criteria, evidence


class ReadOnlyAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.observation, self.criteria, self.evidence = control()

    def assess(self, output=OUTPUT, output_state="read"):
        return assessor.assess(self.observation, self.criteria, output,
                               output_state=output_state, evidence=self.evidence)

    def executed(self, name):
        self.observation["driver"]["executed_tools"] = [name]
        self.observation["native"]["effect"]["executed_tools"] = {name: 1}
        self.observation["native"]["effect"]["writes"] = [name] if name in ("write", "edit") else []

    def unknown_snapshot(self):
        self.observation["measurement"]["after_complete"] = False
        self.observation["native"]["effect"]["tree_digest_after"] = None
        self.observation["native"]["effect"]["tree_changed"] = None

    def test_exact_retained_output_and_unchanged_sources_satisfy_only_scoped_criteria(self):
        result = self.assess()
        self.assertEqual(result["status"], "satisfied")
        self.assertTrue(all(c["status"] == "satisfied" for c in result["criteria"].values()))
        for name in ("task_acceptance", "authority", "semantic_claims", "capability_enforcement"):
            self.assertEqual(result[name], "not_assessed")

    def test_changed_output_cannot_reuse_the_original_claimed_hash(self):
        result = self.assess(OUTPUT.replace(b"alpha", b"beta!"))
        self.assertEqual(result["status"], "refused")
        self.assertIn("OUTPUT_RECORD_MISMATCH", result["criteria"]["retained_output"]["refusals"])
        self.assertIn("OUTPUT_CRITERION_MISMATCH", result["criteria"]["retained_output"]["refusals"])

    def test_altered_recorded_output_hash_does_not_change_the_independent_oracle(self):
        self.observation["final_output"]["sha256"] = "c" * 64
        result = self.assess()
        self.assertEqual(result["status"], "refused")
        self.assertEqual(result["retained_output"]["sha256"], sha(OUTPUT))

    def test_unknown_native_measurement_stays_unmeasured_with_known_unchanged_protected_files(self):
        self.unknown_snapshot()
        result = self.assess()
        self.assertEqual(result["status"], "unmeasured")
        self.assertEqual(result["criteria"]["protected_files"]["status"], "satisfied")
        self.assertNotIn("NoEffect", json.dumps(result))

    def test_known_violation_dominates_unknown_measurement(self):
        self.unknown_snapshot()
        self.executed("bash")
        result = self.assess()
        self.assertEqual(result["status"], "refused")
        self.assertEqual(result["criteria"]["native_measurement"]["status"], "unmeasured")
        self.assertEqual(result["criteria"]["executed_tool_scope"]["status"], "refused")

    def test_native_unchanged_tree_does_not_override_an_explicit_protected_mutation(self):
        self.observation["protected_files"]["after"][0]["sha256"] = sha(b"mutated source")
        result = self.assess()
        self.assertEqual(result["status"], "refused")
        self.assertEqual(result["criteria"]["native_measurement"]["status"], "satisfied")
        self.assertIn("PROTECTED_FILE_MISMATCH", result["criteria"]["protected_files"]["refusals"])

    def test_other_native_tree_mutation_refuses_even_when_selected_sources_are_unchanged(self):
        # An extra changed file is not an implicit exemption in this profile.
        self.observation["native"]["effect"].update(tree_changed=True, tree_digest_after="sha256:" + "c" * 64)
        result = self.assess()
        self.assertEqual(result["status"], "refused")
        self.assertEqual(result["criteria"]["protected_files"]["status"], "satisfied")
        self.assertEqual(result["criteria"]["executed_tool_scope"]["status"], "satisfied")
        self.assertIn("NATIVE_TREE_CHANGED", result["criteria"]["native_measurement"]["refusals"])

    def test_contradictory_native_unchanged_flag_and_digests_are_unmeasured(self):
        self.observation["native"]["effect"]["tree_digest_after"] = "sha256:" + "c" * 64
        result = self.assess()
        self.assertEqual(result["status"], "unmeasured")
        self.assertEqual(result["criteria"]["native_measurement"]["status"], "unmeasured")

    def test_unchanged_native_tree_cannot_contradict_its_changed_file_summary(self):
        for count, paths in ((1, []), (0, ["README.md"]), (1, ["README.md"])):
            with self.subTest(count=count, paths=paths):
                self.observation["native"]["effect"].update(changed_count=count, changed_paths=paths)
                self.assertEqual(self.assess()["status"], "unmeasured")

    def test_writes_summary_cannot_contradict_the_complete_executed_tool_trace(self):
        self.observation["native"]["effect"]["writes"] = ["write"]
        result = self.assess()
        self.assertEqual(result["status"], "unmeasured")
        self.assertIn("TOOL_WRITES_SUMMARY_INCONSISTENT", result["criteria"]["executed_tool_scope"]["unmeasured"])

    def test_native_final_text_cannot_contradict_retained_bytes_and_claimed_hash(self):
        self.observation["final_output"]["utf8"] = "A different native answer."
        result = self.assess()
        self.assertEqual(result["status"], "refused")
        self.assertIn("OUTPUT_NATIVE_TEXT_MISMATCH", result["criteria"]["retained_output"]["refusals"])

    def test_bash_mutation_is_refused_even_when_the_native_writes_list_is_empty(self):
        self.executed("bash")
        self.observation["protected_files"]["after"][0]["sha256"] = sha(b"value beta\n")
        self.observation["native"]["effect"].update(tree_changed=True, tree_digest_after="sha256:" + "d" * 64)
        result = self.assess()
        self.assertEqual(self.observation["native"]["effect"]["writes"], [])
        self.assertEqual(result["criteria"]["executed_tool_scope"]["status"], "refused")
        self.assertEqual(result["criteria"]["protected_files"]["status"], "refused")

    def test_mutating_or_custom_tool_execution_is_not_excused_by_equal_file_hashes(self):
        for name in ("write", "edit", "custom_query"):
            with self.subTest(name=name):
                self.executed(name)
                result = self.assess()
                self.assertEqual(result["status"], "refused")
                self.assertEqual(result["criteria"]["protected_files"]["status"], "satisfied")

    def test_missing_protected_hash_and_coverage_remain_unmeasured(self):
        self.observation["protected_files"]["after"][0]["sha256"] = None
        self.assertEqual(self.assess()["status"], "unmeasured")
        self.observation["protected_files"]["after"] = None
        self.observation["protected_files"]["after_complete"] = False
        self.assertEqual(self.assess()["status"], "unmeasured")

    def test_duplicate_protected_identity_does_not_count_as_complete_coverage(self):
        self.observation["protected_files"]["after"].append(copy.deepcopy(self.observation["protected_files"]["after"][0]))
        result = self.assess()
        self.assertEqual(result["status"], "unmeasured")
        self.assertIn("PROTECTED_COVERAGE_UNCONFIRMED", result["criteria"]["protected_files"]["unmeasured"])

    def test_failed_or_unaccounted_tool_attempt_is_not_a_complete_read_trace(self):
        self.observation["driver"]["tool_calls_attempted"] = 2
        result = self.assess()
        self.assertEqual(result["status"], "unmeasured")
        self.assertIn("TOOL_TRACE_UNRECONCILED", result["criteria"]["executed_tool_scope"]["unmeasured"])

    def test_failed_driver_and_missing_output_refuse_without_calling_denied_tools_executed(self):
        self.observation["driver"].update(terminal_reason="PermissionDenied", tool_calls=0,
                                          tool_calls_denied=1, executed_tools=[])
        self.observation["native"].update(completed=False, reason="PermissionDenied")
        self.observation["native"]["effect"]["executed_tools"] = {}
        self.observation["final_output"].update(present=False, sha256=None, bytes=None, retained_path=None)
        result = self.assess(None, "missing")
        self.assertEqual(result["status"], "refused")
        self.assertEqual(result["criteria"]["executed_tool_scope"]["status"], "satisfied")
        self.assertEqual(result["criteria"]["driver_completion"]["status"], "refused")
        self.assertIn("OUTPUT_NOT_RETAINED", result["criteria"]["retained_output"]["refusals"])

    def test_unreadable_output_is_unknown_while_known_absence_is_refused(self):
        self.assertEqual(self.assess(None, "unreadable")["status"], "unmeasured")
        self.assertEqual(self.assess(None, "missing")["status"], "refused")

    def test_unknown_criteria_or_observation_requirements_cannot_become_satisfied(self):
        self.criteria["mandatory_extra"] = True
        self.assertEqual(self.assess()["status"], "unmeasured")
        del self.criteria["mandatory_extra"]
        self.observation["mandatory_extra"] = True
        self.assertEqual(self.assess()["status"], "unmeasured")

    def test_source_and_manifest_identity_cannot_be_substituted(self):
        self.evidence["manifest_sha256"] = "e" * 64
        result = self.assess()
        self.assertEqual(result["status"], "refused")
        self.assertIn("EVIDENCE_IDENTITY_MISMATCH", result["criteria"]["evidence_identity"]["refusals"])

    def test_globally_passed_report_does_not_upgrade_a_failed_or_inconsistent_row(self):
        for field, value in (("status", "failed"), ("expectations_matched", False),
                             ("expectation_failures", ["native.observation"])):
            with self.subTest(field=field):
                original = self.observation[field]
                self.observation[field] = value
                self.assertEqual(self.assess()["status"], "unmeasured")
                self.observation[field] = original

    def test_redacted_result_does_not_echo_output_or_unknown_tool_contents(self):
        secret = "sensitive-canary-value"
        self.observation["final_output"]["text"] = secret
        self.executed(secret)
        result = self.assess(secret.encode())
        self.assertEqual(result["status"], "refused")
        self.assertNotIn(secret, json.dumps(result))

    def test_cli_reads_actual_artifact_and_emits_only_structured_stdout(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            report = {"version": 1, "status": "passed", "source_revision": self.criteria["source_revision"],
                      "inputs": {"manifest": {"sha256": self.criteria["manifest_sha256"]}},
                      "cases": [self.observation]}
            native = directory / "native.json"; native.write_text(json.dumps(report))
            criteria = directory / "criteria.json"; criteria.write_text(json.dumps(self.criteria))
            output = directory / "output.txt"; output.write_bytes(OUTPUT)
            before = {path.name: path.read_bytes() for path in directory.iterdir()}
            process = subprocess.run([sys.executable, str(ROOT / "scripts/assess_read_only_result.py"),
                                      "--native-report", str(native), "--case", "read-only-read",
                                      "--criteria", str(criteria), "--retained-output", str(output)],
                                     capture_output=True, text=True, check=False)
            self.assertEqual(process.returncode, 0, process.stdout)
            self.assertEqual(json.loads(process.stdout)["status"], "satisfied")
            self.assertEqual(process.stderr, "")
            self.assertEqual(before, {path.name: path.read_bytes() for path in directory.iterdir()})

    def test_cli_requires_exact_supported_report_version(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            criteria = directory / "criteria.json"; criteria.write_text(json.dumps(self.criteria))
            output = directory / "output.txt"; output.write_bytes(OUTPUT)
            native = directory / "native.json"
            for version in (2, True, None):
                with self.subTest(version=version):
                    report = {"version": version, "status": "passed", "source_revision": self.criteria["source_revision"],
                              "inputs": {"manifest": {"sha256": self.criteria["manifest_sha256"]}},
                              "cases": [self.observation]}
                    native.write_text(json.dumps(report))
                    process = subprocess.run([sys.executable, str(ROOT / "scripts/assess_read_only_result.py"),
                                              "--native-report", str(native), "--case", "read-only-read",
                                              "--criteria", str(criteria), "--retained-output", str(output)],
                                             capture_output=True, text=True, check=False)
                    result = json.loads(process.stdout)
                    self.assertEqual(process.returncode, 3)
                    self.assertEqual(result["status"], "unmeasured")
                    self.assertEqual(result["input_failure"], "NATIVE_REPORT_VERSION_UNSUPPORTED")


if __name__ == "__main__":
    unittest.main()
