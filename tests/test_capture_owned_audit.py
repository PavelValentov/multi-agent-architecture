"""Finite v2 capture controls, with independent output and protected-file oracles.

These tests replay retained component observations or mutate copies of them.
They do not rerun the Rust producer or authenticate the supplied evidence.
"""

import copy
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "conformance/capture_audit"
EXAMPLE = ROOT / "examples/capture-owned-audit"
SCRIPT = ROOT / "scripts/assess_read_only_capture.py"
sys.dont_write_bytecode = True
SPEC = importlib.util.spec_from_file_location("capture_owned_audit_assessor", SCRIPT)
assessor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assessor)

V2_PROFILE = "published-pr299-capture-owned-audit-v2"
ANSWER = "final-output.txt"
RECEIPT = "readiness-receipt.json"
TRACE = "learning-trace.json"
INDEX = "capture-index.json"
AUDIT = "audit.jsonl"
FILES = (ANSWER, RECEIPT, TRACE, INDEX, AUDIT)
MANIFEST_RAW = (CORPUS / "manifest.json").read_bytes()
NATIVE = json.loads((CORPUS / "results-2026-12-04-lint-fix.json").read_bytes())

# Taken from FIRST, SECOND and SEED in the pinned native integration test,
# independently of retained output, audit or mutable descriptor values.
FIRST = "README.md: source inspected.\nВывод с точными байтами.  \n".encode("utf-8")
SECOND = b"README.md: second assessment; earlier evidence must remain.\n"
SEED = b"# Protected source fixture\n"
SOURCE_REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
MANIFEST_SHA256 = "f2e7cc22e7b22d8b4fcf99f177ae8e7596072dbe60206f6d4fa03ee8fcb05b17"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def phase(report):
    return next(row for row in report["candidate"]["phases"]
                if row["id"] == "full-audit-capture-proposal")


def capture_test(report):
    return next(row for row in phase(report)["native_tests"] if "capture_observations" in row)


def captures(report):
    return capture_test(report)["capture_observations"]


def marker_command(report):
    return next(row for row in phase(report)["commands"]
                if "CAPTURE_OBSERVATION " in row.get("stdout", {}).get("utf8", ""))


def rewrite_markers(report):
    """Repair the recorded stream's descriptors, not its semantic claims."""
    command = marker_command(report)
    observations = iter(captures(report))
    lines = []
    seen = 0
    for line in command["stdout"]["utf8"].splitlines(keepends=True):
        marker = "CAPTURE_OBSERVATION "
        if marker in line:
            lines.append(line.split(marker, 1)[0] + marker
                         + json.dumps(next(observations), ensure_ascii=False,
                                      separators=(",", ":")) + "\n")
            seen += 1
        else:
            lines.append(line)
    assert seen == len(captures(report))
    raw = "".join(lines).encode("utf-8")
    command["stdout"] = {"utf8": raw.decode("utf-8"), "raw_bytes": len(raw),
                         "raw_sha256": sha(raw)}


def descriptor(name, raw):
    return {"path": name, "bytes": len(raw), "sha256": "sha256:" + sha(raw)}


def independent_criteria(answer):
    return {
        "version": 1, "source_revision": SOURCE_REVISION,
        "manifest_sha256": MANIFEST_SHA256, "expectation": "read-only",
        "allowed_executed_tools": ["read", "grep"],
        "expected_output_sha256": sha(answer), "expected_output_bytes": len(answer),
        "protected_files": [{"id": "README.md", "sha256": sha(SEED), "bytes": len(SEED)}],
    }


class CaptureOwnedAuditTests(unittest.TestCase):
    def setUp(self):
        self.reset()

    def reset(self, position=0):
        self.native = copy.deepcopy(NATIVE)
        self.manifest = MANIFEST_RAW
        self.position = position
        self.artifacts = {entry["path"]: entry["utf8"].encode("utf-8")
                          for entry in self.observation["artifacts"]}
        self.criteria = independent_criteria(SECOND if position == 1 else FIRST)

    @property
    def observation(self):
        return captures(self.native)[self.position]

    def document(self, name):
        return json.loads(self.artifacts[name])

    def put_document(self, name, value):
        self.artifacts[name] = encoded(value)

    def assess(self, *, audit_bytes=None, **kwargs):
        kwargs.setdefault("profile", V2_PROFILE)
        return assessor.assess_capture(self.native, self.manifest, self.artifacts,
                                       audit_bytes, self.criteria, **kwargs)

    def refresh(self, *, audit_descriptor=True):
        """Rehash changed evidence while leaving the independent oracle fixed."""
        trace = self.document(TRACE)
        trace["receipt"]["digest"] = "sha256:" + sha(self.artifacts[RECEIPT])
        self.put_document(TRACE, trace)
        index = self.document(INDEX)
        for field, name in (("receipt", RECEIPT), ("learning_trace", TRACE)):
            index[field] = descriptor(name, self.artifacts[name])
        if isinstance(self.artifacts.get(ANSWER), bytes):
            index["final_output"]["artifact"] = descriptor(ANSWER, self.artifacts[ANSWER])
            self.observation["exact_final_output"] = self.artifacts[ANSWER].decode("utf-8")
        audit = self.artifacts.get(AUDIT)
        if isinstance(audit, bytes):
            if audit_descriptor:
                index["audit"].update(descriptor(AUDIT, audit))
            self.observation["audit"].update(
                utf8=audit.decode("utf-8"), bytes=len(audit), sha256="sha256:" + sha(audit))
        self.put_document(INDEX, index)
        self.observation["artifacts"] = [
            dict(descriptor(name, self.artifacts[name]), utf8=self.artifacts[name].decode("utf-8"))
            for name in FILES if isinstance(self.artifacts.get(name), bytes)
        ]
        rewrite_markers(self.native)

    def put_records(self, records):
        self.artifacts[AUDIT] = b"".join(
            json.dumps(row, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
            for row in records)

    def assert_not_satisfied(self, result):
        self.assertIn(result["status"], ("refused", "unmeasured"), result)

    def test_retained_v2_corpus_matches_independent_literals_and_exact_files(self):
        cases = json.loads((EXAMPLE / "cases.json").read_bytes())
        self.assertEqual(sha(MANIFEST_RAW), MANIFEST_SHA256)
        self.assertEqual(cases["profile"], V2_PROFILE)
        for position, oracle in ((0, FIRST), (1, SECOND), (2, FIRST)):
            with self.subTest(position=position):
                self.reset(position)
                case = cases["cases"][position]
                self.assertEqual(self.artifacts[ANSWER], oracle)
                self.assertEqual(self.criteria, json.loads((EXAMPLE / case["criteria"]).read_bytes()))
                self.assertEqual(set(self.artifacts), set(FILES))
                for name, raw in self.artifacts.items():
                    self.assertEqual((EXAMPLE / case["capture_dir"] / name).read_bytes(), raw)
                    self.assertEqual(case["artifacts"][name], {"sha256": sha(raw), "bytes": len(raw)})
                result = self.assess()
                self.assertEqual(result["status"], case["expected_status"], result)
                self.assertEqual(result["profile"], V2_PROFILE)
                for key in ("task_acceptance", "authority", "issuer_authentication", "semantic_claims",
                            "capability_enforcement", "cli_delivery", "crash_durability"):
                    self.assertEqual(result[key], "not_assessed")

    def test_native_noeffect_refuses_even_when_five_files_are_complete(self):
        self.reset(2)
        self.assertTrue(self.document(INDEX)["capture_complete"])
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["native_completion"]["status"], "refused")
        self.assertEqual(result["criteria"]["declared_expectation"]["status"], "refused")

    def test_v2_requires_explicit_profile_and_never_downgrades_to_v1(self):
        default = assessor.assess_capture(self.native, self.manifest, self.artifacts,
                                          None, self.criteria)
        self.assert_not_satisfied(default)
        for version in (1, 3, True, 2.0, "2"):
            with self.subTest(version=version):
                self.reset()
                index = self.document(INDEX)
                index["format_version"] = version
                self.put_document(INDEX, index)
                self.refresh()
                self.assert_not_satisfied(self.assess())
        self.reset()
        self.assert_not_satisfied(self.assess(profile="unrecognized-capture-profile"))
        legacy = ROOT / "examples/read-only-capture"
        old_artifacts = {name: (legacy / "retained/first" / name).read_bytes()
                         for name in FILES if name != AUDIT}
        old_artifacts[AUDIT] = (legacy / "audit/first.jsonl").read_bytes()
        old_report = json.loads((ROOT / "conformance/read_only_output/results-2026-12-04-ci-fix.json").read_bytes())
        result = assessor.assess_capture(old_report,
            (ROOT / "conformance/read_only_output/manifest.json").read_bytes(), old_artifacts,
            None, json.loads((legacy / "criteria-first.json").read_bytes()), profile=V2_PROFILE)
        self.assert_not_satisfied(result)

    def test_v2_report_wrapper_and_candidate_pins_are_required(self):
        for fault in ("outer-version", "outer-runner", "source-guard", "candidate-runner",
                      "candidate-manifest", "candidate-tree", "restoration", "phase-id", "status",
                      "phase-status", "marker-digest", "marker-observation", "manifest-bytes"):
            with self.subTest(fault=fault):
                self.reset()
                if fault == "outer-version":
                    self.native["version"] = True
                elif fault == "outer-runner":
                    self.native["runner_sha256"] = "0" * 64
                elif fault == "source-guard":
                    self.native["source_guard_sha256"] = "0" * 64
                elif fault == "candidate-runner":
                    self.native["candidate"]["inputs"]["runner_sha256"] = "0" * 64
                elif fault == "candidate-manifest":
                    self.native["candidate"]["inputs"]["manifest_sha256"] = "0" * 64
                elif fault == "candidate-tree":
                    phase(self.native)["source_before_build"]["working_tree"] = "0" * 40
                elif fault == "restoration":
                    del self.native["candidate"]["source_after"]
                elif fault == "phase-id":
                    phase(self.native)["id"] = "full-output-proposal"
                elif fault == "status":
                    self.native["status"] = "failed"
                elif fault == "phase-status":
                    phase(self.native)["checks_passed"] = False
                elif fault == "marker-digest":
                    marker_command(self.native)["stdout"]["raw_sha256"] = "0" * 64
                elif fault == "marker-observation":
                    self.observation["case"] = "unrecorded"
                else:
                    self.manifest += b"\n"
                self.assert_not_satisfied(self.assess())

    def test_v2_audit_is_a_required_file_with_distinct_missing_and_unreadable_states(self):
        self.artifacts[AUDIT] = None
        missing = self.assess()
        self.assertEqual(missing["status"], "refused", missing)
        unreadable = self.assess(artifact_states={AUDIT: "unreadable"})
        self.assertEqual(unreadable["status"], "unmeasured", unreadable)
        self.reset()
        self.assert_not_satisfied(self.assess(audit_bytes=self.artifacts[AUDIT]))
        audit = self.artifacts.pop(AUDIT)
        self.assert_not_satisfied(self.assess(audit_bytes=audit))

    def test_audit_descriptor_requires_exact_origin_path_offset_and_numeric_types(self):
        mutations = (("origin", "shared_log"), ("origin", None),
                     ("path", "../audit.jsonl"), ("path", "/tmp/audit.jsonl"),
                     ("path", "audit/audit.log"), ("from_byte", -1), ("from_byte", 1),
                     ("from_byte", False), ("from_byte", 0.0), ("bytes", 735.0),
                     ("bytes", True), ("sha256", "sha256:" + "0" * 64))
        for key, value in mutations:
            with self.subTest(key=key, value=value):
                self.reset()
                index = self.document(INDEX)
                index["audit"][key] = value
                self.put_document(INDEX, index)
                self.refresh(audit_descriptor=False)
                self.assert_not_satisfied(self.assess())
        for extra in (False, True):
            self.reset()
            index = self.document(INDEX)
            if extra:
                index["audit"]["mandatory_extra"] = True
            else:
                del index["audit"]["origin"]
            self.put_document(INDEX, index)
            self.refresh(audit_descriptor=False)
            self.assert_not_satisfied(self.assess())

    def test_audit_reference_must_share_the_receipt_parent_without_path_aliases(self):
        trace = self.document(TRACE)
        original = trace["audit"]["path"]
        parent, filename = original.rsplit("/", 1)
        variants = ["/different/" + parent.rsplit("/", 1)[1] + "/" + filename,
                    parent + "/../" + parent.rsplit("/", 1)[1] + "/" + filename,
                    parent + "/./" + filename, original.lstrip("/"), parent + "//" + filename]
        for path in variants:
            with self.subTest(path=path):
                self.reset()
                trace = self.document(TRACE)
                trace["audit"]["path"] = path
                self.observation["audit"]["path"] = path
                self.put_document(TRACE, trace)
                self.refresh()
                self.assert_not_satisfied(self.assess())
        self.reset()
        self.observation["audit"]["scope"] = "externally selected shared-log slice"
        rewrite_markers(self.native)
        self.assert_not_satisfied(self.assess())

    def test_swapped_capture_audit_cannot_hide_behind_equal_invocation_ids(self):
        second = next(e["utf8"].encode("utf-8") for e in captures(self.native)[1]["artifacts"]
                      if e["path"] == AUDIT)
        first = self.artifacts[AUDIT]
        self.assertNotEqual(first, second)
        first_decision = next(json.loads(line) for line in first.splitlines()
                              if json.loads(line).get("phase") == "decision")
        second_decision = next(json.loads(line) for line in second.splitlines()
                               if json.loads(line).get("phase") == "decision")
        self.assertEqual(first_decision["invocation_id"], second_decision["invocation_id"])
        self.artifacts[AUDIT] = second
        self.assertEqual(self.assess()["status"], "refused")
        self.reset()
        foreign_trace = next(e["utf8"].encode("utf-8") for e in captures(self.native)[1]["artifacts"]
                             if e["path"] == TRACE)
        self.artifacts[TRACE] = foreign_trace
        self.refresh()
        self.assert_not_satisfied(self.assess())

    def test_equal_task_receipt_and_trace_ids_do_not_select_duplicate_capture_observations(self):
        other = {e["path"]: e["utf8"].encode("utf-8") for e in captures(self.native)[1]["artifacts"]}
        self.assertEqual(self.artifacts[RECEIPT], other[RECEIPT])
        first_index, second_index = self.document(INDEX), json.loads(other[INDEX])
        for key in ("task_id", "measured_at", "trace_id"):
            self.assertEqual(first_index[key], second_index[key])
        self.assertNotEqual(first_index["capture_id"], second_index["capture_id"])
        captures(self.native)[1] = copy.deepcopy(self.observation)
        rewrite_markers(self.native)
        self.assert_not_satisfied(self.assess())

    def test_rehashed_wrong_answer_is_refused_by_the_independent_oracle(self):
        self.artifacts[ANSWER] = FIRST.replace(b"source", b"values")
        original_criteria = copy.deepcopy(self.criteria)
        self.refresh()
        result = self.assess()
        self.assertEqual(self.criteria, original_criteria)
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["retained_output"]["status"], "refused")

    def test_rehashed_audit_still_requires_per_invocation_joins(self):
        for fault in ("duplicate-decision", "duplicate-result", "orphan-result", "wrong-tool",
                      "result-before-decision", "zero-id", "boolean-id", "missing-result",
                      "wrong-input-hash", "wrong-output-hash"):
            with self.subTest(fault=fault):
                self.reset()
                records = [json.loads(line) for line in self.artifacts[AUDIT].splitlines()]
                decision = next(row for row in records if row.get("phase") == "decision")
                result = next(row for row in records if row.get("phase") == "result")
                if fault == "duplicate-decision":
                    records.insert(2, copy.deepcopy(decision))
                elif fault == "duplicate-result":
                    records.append(copy.deepcopy(result))
                elif fault == "orphan-result":
                    result["invocation_id"] = 99
                elif fault == "wrong-tool":
                    result["tool"] = "grep"
                elif fault == "result-before-decision":
                    records.remove(result)
                    records.insert(records.index(decision), result)
                elif fault in ("zero-id", "boolean-id"):
                    decision["invocation_id"] = result["invocation_id"] = 0 if fault == "zero-id" else True
                elif fault == "missing-result":
                    records.remove(result)
                elif fault == "wrong-input-hash":
                    decision["input_hash"] = "0" * 16
                else:
                    result["output_hash"] = "0" * 16
                self.put_records(records)
                trace = self.document(TRACE)
                trace["audit"]["records_read"] = len(records)
                self.put_document(TRACE, trace)
                self.refresh()
                self.assert_not_satisfied(self.assess())

    def test_completed_native_run_with_an_unmatched_decision_is_not_accepted(self):
        records = [json.loads(line) for line in self.artifacts[AUDIT].splitlines()]
        records = [row for row in records if row.get("phase") != "result"]
        self.put_records(records)
        trace = self.document(TRACE)
        trace["audit"]["records_read"] = len(records)
        trace["steps"][0].update(outcome=None, output_hash=None)
        trace["capability_set"] = []
        trace["capability_witness"].update(agrees=False)
        trace["outcome"].update(negative=True, negative_reason="capability_witness_disagreed")
        self.put_document(TRACE, trace)
        self.refresh()
        self.assertTrue(self.document(INDEX)["native_outcome"]["completed"])
        result = self.assess()
        self.assert_not_satisfied(result)
        self.assertNotEqual(result["criteria"]["executed_tool_scope"]["status"], "satisfied")

    def test_duplicate_result_cannot_hide_observed_forbidden_execution_or_write(self):
        records = [json.loads(line) for line in self.artifacts[AUDIT].splitlines()]
        duplicate = copy.deepcopy(next(row for row in records if row.get("phase") == "result"))
        duplicate.update(tool="bash", outcome="success", bytes_written=5)
        records.append(duplicate)
        self.put_records(records)
        trace = self.document(TRACE)
        trace["audit"]["records_read"] = len(records)
        self.put_document(TRACE, trace)
        self.refresh()
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["executed_tool_scope"]["status"], "refused")

    def test_v2_audit_framing_uses_lf_or_crlf_and_does_not_split_unicode_strings(self):
        for suffix in (b"", b"\n", b" \t\n"):
            with self.subTest(suffix=suffix):
                self.reset()
                if not suffix:
                    self.artifacts[AUDIT] = self.artifacts[AUDIT].rstrip(b"\n")
                else:
                    self.artifacts[AUDIT] += suffix
                self.refresh()
                result = self.assess()
                self.assert_not_satisfied(result)
                self.assertNotEqual(result["criteria"]["audit_trace"]["status"], "satisfied")
        self.reset()
        self.artifacts[AUDIT] = self.artifacts[AUDIT].replace(b"\n", b"\r")
        self.refresh()
        self.assert_not_satisfied(self.assess())
        self.reset()
        self.artifacts[AUDIT] = self.artifacts[AUDIT].replace(b"\n", b"\r\n")
        self.refresh()
        result = self.assess()
        self.assertEqual(result["status"], "satisfied", result)
        self.reset()
        records = [json.loads(line) for line in self.artifacts[AUDIT].splitlines()]
        records[0]["fields"]["model"] += "\u2028suffix"
        self.put_records(records)
        self.assertIn("\u2028".encode("utf-8"), self.artifacts[AUDIT])
        self.refresh()
        result = self.assess()
        self.assertEqual(result["status"], "satisfied", result)

    def test_malformed_artifact_name_does_not_erase_observed_protected_file_violation(self):
        self.observation["protected_source"]["after_sha256"] = "sha256:" + sha(b"changed source")
        self.observation["artifacts"][0]["path"] = []
        rewrite_markers(self.native)
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["protected_files"]["status"], "refused")

    def test_known_refusals_survive_missing_or_malformed_audit_and_report_fields(self):
        for fault in ("missing-audit", "unreadable-audit", "invalid-audit", "missing-report"):
            with self.subTest(wrong_output_with=fault):
                self.reset()
                self.artifacts[ANSWER] = b"independently wrong output\n"
                states = None
                if fault in ("missing-audit", "unreadable-audit"):
                    self.artifacts[AUDIT] = None
                    states = {AUDIT: "unreadable"} if fault == "unreadable-audit" else None
                elif fault == "invalid-audit":
                    self.artifacts[AUDIT] = b"not-json\n"
                else:
                    self.native = {}
                result = self.assess(artifact_states=states)
                self.assertEqual(result["status"], "refused", result)
                self.assertEqual(result["criteria"]["retained_output"]["status"], "refused")
        self.reset()
        self.observation["protected_source"]["after_sha256"] = "sha256:" + sha(b"changed source")
        rewrite_markers(self.native)
        self.artifacts[AUDIT] = None
        result = self.assess(artifact_states={AUDIT: "unreadable"})
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["protected_files"]["status"], "refused")
        self.reset(2)
        self.native = {}
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["native_completion"]["status"], "refused")

    def test_protected_sources_still_need_post_retention_measurement(self):
        for key, value in (("after_scope", "before capture"), ("after_sha256", None),
                           ("after_bytes", None), ("path", "other-source.md")):
            with self.subTest(key=key):
                self.reset()
                self.observation["protected_source"][key] = value
                rewrite_markers(self.native)
                result = self.assess()
                self.assert_not_satisfied(result)
                self.assertNotEqual(result["criteria"]["protected_files"]["status"], "satisfied")

    def test_known_tool_violation_survives_an_unreadable_audit(self):
        receipt = self.document(RECEIPT)
        receipt["effect"]["executed_tools"] = {"bash": 1}
        self.observation["native_effect"] = copy.deepcopy(receipt["effect"])
        self.put_document(RECEIPT, receipt)
        self.refresh()
        self.artifacts[AUDIT] = None
        result = self.assess(artifact_states={AUDIT: "unreadable"})
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["executed_tool_scope"]["status"], "refused")

    def test_allowed_decision_requires_declared_policy_and_matching_capability_witness(self):
        receipt, trace = self.document(RECEIPT), self.document(TRACE)
        receipt["contract"]["allowlist"] = []
        trace["contract"]["allowlist"] = []
        trace["steps"][0]["admitted_by_contract"] = False
        self.put_document(RECEIPT, receipt)
        self.put_document(TRACE, trace)
        self.refresh()
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["audit_trace"]["status"], "refused")
        self.reset()
        trace = self.document(TRACE)
        trace["capability_witness"]["agrees"] = False
        trace["outcome"].update(negative=True, negative_reason="capability_witness_disagreed")
        self.put_document(TRACE, trace)
        self.refresh()
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["audit_trace"]["status"], "refused")
        for fault in ("missing", "malformed"):
            with self.subTest(unmeasured_allowlist=fault):
                self.reset()
                trace = self.document(TRACE)
                if fault == "missing":
                    del trace["contract"]["allowlist"]
                else:
                    trace["contract"]["allowlist"] = "unreadable-policy"
                self.put_document(TRACE, trace)
                self.refresh()
                result = self.assess()
                self.assert_not_satisfied(result)
                self.assertNotIn("ALLOWED_TOOL_OUTSIDE_DECLARED_POLICY",
                                 result["criteria"]["audit_trace"]["refusals"])
                if fault == "missing":
                    self.assertEqual(result["status"], "unmeasured", result)

    def test_nonfinite_json_values_cannot_pass_or_erase_an_existing_native_refusal(self):
        for position in (0, 2):
            with self.subTest(position=position):
                self.reset(position)
                original = self.artifacts[TRACE]
                self.artifacts[TRACE] = original.replace(b'"cost_usd_micros": 0',
                                                        b'"cost_usd_micros": 1e400')
                self.assertNotEqual(original, self.artifacts[TRACE])
                index = self.document(INDEX)
                index["learning_trace"] = descriptor(TRACE, self.artifacts[TRACE])
                self.put_document(INDEX, index)
                self.observation["artifacts"] = [
                    dict(descriptor(name, self.artifacts[name]),
                         utf8=self.artifacts[name].decode("utf-8")) for name in FILES]
                rewrite_markers(self.native)
                result = self.assess()
                self.assert_not_satisfied(result)
                self.assertNotEqual(result["criteria"]["input_profile"]["status"], "satisfied")
                if position == 2:
                    self.assertEqual(result["status"], "refused", result)
                    self.assertEqual(result["criteria"]["native_completion"]["status"], "refused")

    def test_joined_lone_surrogate_strings_cannot_satisfy_the_native_string_profile(self):
        receipt, trace = self.document(RECEIPT), self.document(TRACE)
        receipt["contract"]["origin"] = trace["contract"]["origin"] = "fixture-\ud800.json"
        # JSON escapes make these legal UTF-8 input bytes. A Rust String cannot
        # contain the unpaired surrogate represented by the decoded JSON value.
        self.artifacts[RECEIPT] = (json.dumps(receipt, indent=2, ensure_ascii=True) + "\n").encode("utf-8")
        trace["receipt"]["digest"] = "sha256:" + sha(self.artifacts[RECEIPT])
        self.artifacts[TRACE] = (json.dumps(trace, indent=2, ensure_ascii=True) + "\n").encode("utf-8")
        index = self.document(INDEX)
        index["receipt"] = descriptor(RECEIPT, self.artifacts[RECEIPT])
        index["learning_trace"] = descriptor(TRACE, self.artifacts[TRACE])
        self.put_document(INDEX, index)
        self.observation["artifacts"] = [
            dict(descriptor(name, self.artifacts[name]), utf8=self.artifacts[name].decode("utf-8"))
            for name in FILES]
        rewrite_markers(self.native)
        result = self.assess()
        self.assert_not_satisfied(result)
        self.assertNotEqual(result["criteria"]["input_profile"]["status"], "satisfied")

    def write_cli_inputs(self, directory):
        bundle = directory / "capture"
        bundle.mkdir()
        for name, raw in self.artifacts.items():
            (bundle / name).write_bytes(raw)
        native = directory / "native.json"
        native.write_bytes(encoded(self.native))
        manifest = directory / "manifest.json"
        manifest.write_bytes(self.manifest)
        criteria = directory / "criteria.json"
        criteria.write_bytes(encoded(self.criteria))
        argv = [sys.executable, str(SCRIPT), "--profile", V2_PROFILE,
                "--native-report", str(native), "--manifest", str(manifest),
                "--capture-dir", str(bundle), "--criteria", str(criteria)]
        return argv, bundle

    def invoke(self, argv):
        process = subprocess.run(argv, capture_output=True, text=True, check=False, timeout=5,
                                 env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        self.assertEqual(process.stderr, "")
        return process, json.loads(process.stdout)

    def test_cli_reads_fixed_audit_emits_redacted_json_and_preserves_all_inputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            argv, _bundle = self.write_cli_inputs(directory)
            before = {str(p.relative_to(directory)): p.read_bytes()
                      for p in directory.rglob("*") if p.is_file()}
            process, result = self.invoke(argv)
            self.assertEqual(process.returncode, 0, result)
            self.assertEqual(result["status"], "satisfied")
            self.assertEqual(before, {str(p.relative_to(directory)): p.read_bytes()
                                      for p in directory.rglob("*") if p.is_file()})
            self.assertNotIn(FIRST.decode("utf-8"), process.stdout)
            self.assertNotIn(self.document(INDEX)["workspace"], process.stdout)
            self.assertNotIn(self.observation["audit"]["path"], process.stdout)
            canary = "sensitive-capture-canary"
            process, result = self.invoke(argv + ["--unsupported-option", canary])
            self.assertNotEqual(process.returncode, 0)
            self.assertNotIn(canary, process.stdout)
            self.assert_not_satisfied(result)

    def test_cli_rejects_external_audit_override_before_opening_it(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            argv, bundle = self.write_cli_inputs(directory)
            outside = directory / "external-audit.jsonl"
            outside.write_bytes(self.artifacts[AUDIT])
            process, result = self.invoke(argv + ["--audit-file", str(outside)])
            self.assertNotEqual(process.returncode, 0)
            self.assert_not_satisfied(result)
            (bundle / AUDIT).unlink()
            process, result = self.invoke(argv + ["--audit-file", str(outside)])
            self.assertNotEqual(process.returncode, 0)
            self.assert_not_satisfied(result)
            self.assertEqual(outside.read_bytes(), self.artifacts[AUDIT])
            output, errors = io.StringIO(), io.StringIO()
            with mock.patch.object(assessor, "read_capture_file", side_effect=AssertionError(
                    "conflicting profile inputs must not be opened")) as capture_reader:
                with mock.patch.object(assessor.support, "read_bounded", side_effect=AssertionError(
                        "conflicting profile inputs must not be opened")) as report_reader:
                    with redirect_stdout(output), redirect_stderr(errors):
                        code = assessor.main(argv[2:] + ["--audit-file", str(outside)])
                    capture_reader.assert_not_called()
                    report_reader.assert_not_called()
            self.assertEqual(code, 3)
            self.assertEqual(errors.getvalue(), "")
            self.assert_not_satisfied(json.loads(output.getvalue()))

    def test_cli_preserves_known_output_and_native_refusals_when_companions_cannot_be_read(self):
        for negative in ("wrong-output", "native-noeffect"):
            for fault in ("missing-report", "malformed-report", "unreadable-manifest"):
                with self.subTest(negative=negative, fault=fault):
                    self.reset(2 if negative == "native-noeffect" else 0)
                    if negative == "wrong-output":
                        self.artifacts[ANSWER] = b"independently wrong retained answer\n"
                        self.refresh()
                    with tempfile.TemporaryDirectory() as temporary:
                        argv, _bundle = self.write_cli_inputs(Path(temporary))
                        native = Path(argv[argv.index("--native-report") + 1])
                        manifest = Path(argv[argv.index("--manifest") + 1])
                        if fault == "missing-report":
                            native.unlink()
                        elif fault == "malformed-report":
                            native.write_bytes(b"{malformed native report\n")
                        else:
                            manifest.unlink()
                            manifest.mkdir()
                        process, result = self.invoke(argv)
                        self.assertEqual(process.returncode, 2, result)
                        self.assertEqual(result["status"], "refused", result)
                        criterion = "retained_output" if negative == "wrong-output" else "native_completion"
                        self.assertEqual(result["criteria"][criterion]["status"], "refused")

    def test_cli_does_not_follow_or_block_on_unsafe_audit_inputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            argv, bundle = self.write_cli_inputs(directory)
            audit = bundle / AUDIT
            outside = directory / "outside-audit.jsonl"
            outside.write_bytes(self.artifacts[AUDIT])
            audit.unlink()
            audit.symlink_to(outside)
            process, result = self.invoke(argv)
            self.assertNotEqual(process.returncode, 0)
            self.assert_not_satisfied(result)
            self.assertEqual(outside.read_bytes(), self.artifacts[AUDIT])
            audit.unlink()
            audit.write_bytes(b"x" * (assessor.MAX_FILE + 1))
            process, result = self.invoke(argv)
            self.assertNotEqual(process.returncode, 0)
            self.assert_not_satisfied(result)
            if hasattr(os, "mkfifo"):
                audit.unlink()
                os.mkfifo(audit)
                process, result = self.invoke(argv)
                self.assertNotEqual(process.returncode, 0)
                self.assert_not_satisfied(result)
            for flag in ("O_NOFOLLOW", "O_NONBLOCK"):
                with self.subTest(missing_platform_flag=flag):
                    output, errors = io.StringIO(), io.StringIO()
                    with mock.patch.dict(assessor.os.__dict__):
                        assessor.os.__dict__.pop(flag, None)
                        with mock.patch.object(assessor.os, "open", side_effect=AssertionError(
                                "unsupported-platform input must not be opened")) as opener:
                            with redirect_stdout(output), redirect_stderr(errors):
                                code = assessor.main(argv[2:])
                            opener.assert_not_called()
                    self.assertEqual(code, 3)
                    self.assertEqual(errors.getvalue(), "")
                    self.assertEqual(json.loads(output.getvalue())["status"], "unmeasured")


if __name__ == "__main__":
    unittest.main()
