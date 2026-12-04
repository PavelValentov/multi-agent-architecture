"""Discriminating checks for the pinned native-capture assessment bridge."""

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
CORPUS = ROOT / "conformance/read_only_output"
SCRIPT = ROOT / "scripts/assess_read_only_capture.py"
sys.dont_write_bytecode = True
SPEC = importlib.util.spec_from_file_location("read_only_capture_assessor", SCRIPT)
assessor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assessor)

ANSWER = "final-output.txt"
RECEIPT = "readiness-receipt.json"
TRACE = "learning-trace.json"
INDEX = "capture-index.json"
FILES = (ANSWER, RECEIPT, TRACE, INDEX)
MANIFEST_RAW = (CORPUS / "manifest.json").read_bytes()
NATIVE = json.loads((CORPUS / "results-2026-12-04-ci-fix.json").read_bytes())

# Independent oracles from the pinned native test's constants, not from the
# observed answer or any digest updated by the mutation helpers below.
FIRST = "README.md: source inspected.\nВывод с точными байтами.  \n".encode("utf-8")
SECOND = b"README.md: second assessment; earlier evidence must remain.\n"
SEED = b"# Protected source fixture\n"
SOURCE_REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
MANIFEST_SHA256 = "545a20a31749556d07117ff41191636f0fc4e7388e144dc62aa8e4e821cb9e11"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def phase(report):
    return next(row for row in report["phases"] if row["id"] == "full-output-proposal")


def capture_test(report):
    return next(row for row in phase(report)["native_tests"] if "capture_observations" in row)


def captures(report):
    return capture_test(report)["capture_observations"]


def marker_command(report):
    return next(row for row in phase(report)["commands"]
                if "CAPTURE_OBSERVATION " in row.get("stdout", {}).get("utf8", ""))


def set_stdout(command, text):
    raw = text.encode("utf-8")
    command["stdout"] = {"utf8": text, "raw_bytes": len(raw), "raw_sha256": sha(raw)}


def rewrite_markers(report):
    """Keep the structured observations and their captured raw stream joined."""
    command = marker_command(report)
    observations = iter(captures(report))
    lines = []
    seen = 0
    for line in command["stdout"]["utf8"].splitlines(keepends=True):
        marker = "CAPTURE_OBSERVATION "
        if marker in line:
            prefix = line.split(marker, 1)[0] + marker
            lines.append(prefix + json.dumps(next(observations), ensure_ascii=False,
                                            separators=(",", ":")) + "\n")
            seen += 1
        else:
            lines.append(line)
    assert seen == len(captures(report))
    set_stdout(command, "".join(lines))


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


class ReadOnlyCaptureTests(unittest.TestCase):
    def setUp(self):
        self.reset()

    def reset(self, position=0):
        self.native = copy.deepcopy(NATIVE)
        self.manifest = MANIFEST_RAW
        self.position = position
        observation = self.observation
        self.artifacts = {entry["path"]: entry["utf8"].encode("utf-8")
                          for entry in observation["artifacts"]}
        self.audit = observation["audit"]["utf8"].encode("utf-8")
        self.criteria = independent_criteria(SECOND if position == 1 else FIRST)

    @property
    def observation(self):
        return captures(self.native)[self.position]

    def document(self, name):
        return json.loads(self.artifacts[name])

    def put_document(self, name, value):
        self.artifacts[name] = encoded(value)

    def assess(self, **kwargs):
        return assessor.assess_capture(self.native, self.manifest, self.artifacts,
                                       self.audit, self.criteria, **kwargs)

    def refresh(self, *, receipt_digest=True):
        """Repair byte descriptors, not semantic joins or independent criteria."""
        if receipt_digest:
            trace = self.document(TRACE)
            trace["receipt"]["digest"] = "sha256:" + sha(self.artifacts[RECEIPT])
            self.put_document(TRACE, trace)
        index = self.document(INDEX)
        for field, name in (("receipt", RECEIPT), ("learning_trace", TRACE)):
            index[field] = descriptor(name, self.artifacts[name])
        if isinstance(self.artifacts.get(ANSWER), bytes):
            index["final_output"]["artifact"] = descriptor(ANSWER, self.artifacts[ANSWER])
            self.observation["exact_final_output"] = self.artifacts[ANSWER].decode("utf-8")
        self.put_document(INDEX, index)
        self.observation["artifacts"] = [
            dict(descriptor(name, self.artifacts[name]), utf8=self.artifacts[name].decode("utf-8"))
            for name in FILES if isinstance(self.artifacts.get(name), bytes)
        ]
        if isinstance(self.audit, bytes):
            self.observation["audit"].update(
                utf8=self.audit.decode("utf-8"), bytes=len(self.audit), sha256="sha256:" + sha(self.audit))
        rewrite_markers(self.native)

    def assert_not_satisfied(self, result):
        self.assertIn(result["status"], ("refused", "unmeasured"), result)

    def test_two_real_read_only_captures_satisfy_only_finite_criteria(self):
        self.assertEqual(sha(MANIFEST_RAW), MANIFEST_SHA256)
        for position, oracle in ((0, FIRST), (1, SECOND)):
            with self.subTest(position=position):
                self.reset(position)
                self.assertEqual(self.artifacts[ANSWER], oracle)
                result = self.assess()
                self.assertEqual(result["status"], "satisfied", result)
                for name in ("task_acceptance", "authority", "semantic_claims", "capability_enforcement"):
                    self.assertEqual(result[name], "not_assessed")
                self.assertNotIn(oracle.decode("utf-8"), json.dumps(result, ensure_ascii=False))

    def test_real_artifact_capture_stays_refused_despite_complete_retention(self):
        self.reset(2)
        self.assertTrue(self.document(INDEX)["capture_complete"])
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["native_completion"]["status"], "refused")
        self.assertEqual(result["criteria"]["declared_expectation"]["status"], "refused")

    def test_capture_identity_disambiguates_equal_case_task_and_trace(self):
        first = self.document(INDEX)
        other = next(entry for entry in captures(self.native)[1]["artifacts"] if entry["path"] == INDEX)
        second = json.loads(other["utf8"])
        for field in ("task_id", "measured_at", "trace_id"):
            self.assertEqual(first[field], second[field])
        self.assertNotEqual(first["capture_id"], second["capture_id"])
        captures(self.native)[1] = copy.deepcopy(self.observation)
        rewrite_markers(self.native)
        self.assert_not_satisfied(self.assess())
        self.reset()
        index = self.document(INDEX)
        index["capture_id"] += "-unrecorded"
        self.put_document(INDEX, index)
        self.assert_not_satisfied(self.assess())

    def test_source_manifest_and_raw_native_marker_cannot_be_substituted(self):
        for fault in ("manifest-bytes", "candidate-tree", "structured-row", "raw-stream", "test-status",
                      "boolean-test-count", "raw-test-summary", "missing-restoration",
                      "candidate-owned-files", "baseline-owned-files", "candidate-index"):
            with self.subTest(fault=fault):
                self.reset()
                if fault == "manifest-bytes":
                    self.manifest += b"\n"
                elif fault == "candidate-tree":
                    phase(self.native)["source_before_build"]["working_tree"] = "0" * 40
                elif fault == "structured-row":
                    self.observation["protected_source"]["after_sha256"] = "sha256:" + "0" * 64
                elif fault == "raw-stream":
                    marker_command(self.native)["stdout"]["raw_sha256"] = "0" * 64
                elif fault == "test-status":
                    capture_test(self.native)["check_passed"] = False
                elif fault == "boolean-test-count":
                    capture_test(self.native)["failed"] = False
                elif fault == "raw-test-summary":
                    command = marker_command(self.native)
                    text = command["stdout"]["utf8"].replace(
                        "test result: ok. 11 passed; 0 failed;", "test result: FAILED. 10 passed; 1 failed;")
                    self.assertNotEqual(text, command["stdout"]["utf8"])
                    set_stdout(command, text)
                elif fault == "missing-restoration":
                    del self.native["source_before"]
                    del self.native["source_after"]
                elif fault == "candidate-owned-files":
                    for name in ("source_before_build", "source_after_checks"):
                        phase(self.native)[name]["owned_files"]["crates/cli/src/main.rs"].update(
                            sha256="0" * 64, git_blob="0" * 40)
                elif fault == "baseline-owned-files":
                    states = [self.native["source_before"], self.native["source_after"]]
                    states.extend(item["source_after_restore"] for item in self.native["phases"])
                    for state in states:
                        state["owned_files"]["crates/cli/src/main.rs"].update(
                            sha256="0" * 64, git_blob="0" * 40)
                else:
                    for name in ("source_before_build", "source_after_checks"):
                        phase(self.native)[name]["index_sha256"] = "0" * 64
                self.assert_not_satisfied(self.assess())

    def test_mutated_answer_cannot_redefine_the_independent_oracle(self):
        self.artifacts[ANSWER] = FIRST.replace(b"source", b"values")
        expected = copy.deepcopy(self.criteria)
        self.refresh()
        self.assertEqual(self.criteria, expected)
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["retained_output"]["status"], "refused")

    def test_artifact_bytes_must_match_every_recorded_digest(self):
        for name in FILES:
            with self.subTest(name=name):
                self.reset()
                self.artifacts[name] += b"\n"
                self.assert_not_satisfied(self.assess())
        self.reset()
        trace = self.document(TRACE)
        trace["receipt"]["digest"] = "sha256:" + "0" * 64
        self.put_document(TRACE, trace)
        self.refresh(receipt_digest=False)
        self.assert_not_satisfied(self.assess())

    def test_rehashed_cross_capture_trace_cannot_be_grafted(self):
        second = next(entry for entry in captures(self.native)[1]["artifacts"] if entry["path"] == TRACE)
        self.artifacts[TRACE] = second["utf8"].encode("utf-8")
        self.refresh()
        result = self.assess()
        self.assert_not_satisfied(result)
        self.assertNotEqual(result["criteria"]["capture_join"]["status"], "satisfied")

    def test_run_identity_and_outcome_joins_are_not_ignored(self):
        mutations = ((RECEIPT, "task_id", "different-synthetic-task"),
                     (TRACE, "recorded_at", "2026-12-05T00:00:00Z"),
                     (INDEX, "workspace", "/unrelated/synthetic-workspace"))
        for name, field, value in mutations:
            with self.subTest(name=name, field=field):
                self.reset()
                value_map = self.document(name)
                value_map[field] = value
                self.put_document(name, value_map)
                self.refresh()
                self.assert_not_satisfied(self.assess())
        self.reset()
        trace = self.document(TRACE)
        trace["outcome"].update(completed=False, reason="NoEffect")
        self.put_document(TRACE, trace)
        self.refresh()
        self.assert_not_satisfied(self.assess())
        for negative, reason in ((True, "run_did_not_complete"), (0, None)):
            with self.subTest(negative=negative):
                self.reset()
                trace = self.document(TRACE)
                trace["outcome"].update(negative=negative, negative_reason=reason)
                self.put_document(TRACE, trace)
                self.refresh()
                self.assert_not_satisfied(self.assess())
        for counter in ("turns", "compactions"):
            with self.subTest(boolean_counter=counter):
                self.reset()
                receipt, index, trace = self.document(RECEIPT), self.document(INDEX), self.document(TRACE)
                receipt["run"][counter] = index["native_outcome"][counter] = False
                if counter == "turns":
                    trace["outcome"][counter] = False
                for name, value in ((RECEIPT, receipt), (INDEX, index), (TRACE, trace)):
                    self.put_document(name, value)
                self.refresh()
                self.assert_not_satisfied(self.assess())
        for field, value in (("allowlist", ["read", "bash"]), ("source", "different-source")):
            with self.subTest(contract_field=field):
                self.reset()
                receipt = self.document(RECEIPT)
                receipt["contract"][field] = value
                self.put_document(RECEIPT, receipt)
                self.refresh()
                self.assert_not_satisfied(self.assess())
        self.reset()
        receipt = self.document(RECEIPT)
        receipt["effect"]["tree_digest_after"] = "sha256:" + "0" * 64
        self.observation["native_effect"] = copy.deepcopy(receipt["effect"])
        self.put_document(RECEIPT, receipt)
        self.refresh()
        self.assert_not_satisfied(self.assess())

    def test_strict_versions_digest_shapes_and_unknown_fields_cannot_pass(self):
        for fault in ("boolean-version", "boolean-native-version", "duplicate-key", "digest-alias",
                      "unknown-field", "float-size", "worktree-type"):
            with self.subTest(fault=fault):
                self.reset()
                index = self.document(INDEX)
                if fault == "duplicate-key":
                    self.artifacts[INDEX] = self.artifacts[INDEX].replace(
                        b'"format_version": 1', b'"format_version": 1, "format_version": 1', 1)
                elif fault in ("digest-alias", "worktree-type"):
                    receipt, trace = self.document(RECEIPT), self.document(TRACE)
                    if fault == "digest-alias":
                        alias = index["contract_digest"].upper()
                        index["contract_digest"] = receipt["contractDigest"] = trace["contract"]["digest"] = alias
                    else:
                        index["worktree_sha"] = receipt["worktree"]["sha"] = trace["worktree_sha"] = True
                    for name, value in ((INDEX, index), (RECEIPT, receipt), (TRACE, trace)):
                        self.put_document(name, value)
                    self.refresh()
                elif fault == "boolean-native-version":
                    self.native["version"] = True
                else:
                    if fault == "boolean-version":
                        index["format_version"] = True
                    elif fault == "unknown-field":
                        index["mandatory_extra"] = True
                    else:
                        index["final_output"]["artifact"]["bytes"] = float(len(FIRST))
                    self.put_document(INDEX, index)
                    # Preserve the deliberate bad descriptor, but join exact
                    # index bytes to the selected raw native observation.
                    selected = next(entry for entry in self.observation["artifacts"] if entry["path"] == INDEX)
                    selected.update(descriptor(INDEX, self.artifacts[INDEX]),
                                    utf8=self.artifacts[INDEX].decode("utf-8"))
                    rewrite_markers(self.native)
                self.assert_not_satisfied(self.assess())

    def test_missing_unreadable_and_blank_output_remain_distinct(self):
        for name in FILES:
            with self.subTest(missing=name):
                self.reset()
                self.artifacts[name] = None
                self.assertEqual(self.assess()["status"], "refused")
        for name in FILES:
            with self.subTest(unreadable=name):
                self.reset()
                self.artifacts[name] = None
                self.assertEqual(self.assess(artifact_states={name: "unreadable"})["status"], "unmeasured")
        for blank in (b"", b" \t\n", "\u2003\n".encode("utf-8")):
            with self.subTest(blank=blank):
                self.reset()
                self.artifacts[ANSWER] = blank
                index = self.document(INDEX)
                index["final_output"]["state"] = "empty" if not blank else "whitespace"
                index["delivery_refusal"] = "FINAL_OUTPUT_BLANK"
                self.put_document(INDEX, index)
                self.refresh()
                self.assertEqual(self.assess()["status"], "refused")
        for field, value in (("capture_complete", False), ("delivery_refusal", "EVIDENCE_CAPTURE_FAILED")):
            with self.subTest(capture_field=field):
                self.reset()
                index = self.document(INDEX)
                index[field] = value
                self.put_document(INDEX, index)
                self.refresh()
                self.assertEqual(self.assess()["status"], "refused")

    def test_post_retention_observation_requires_matching_scope_and_coverage(self):
        for field, value in (("after_scope", "before capture"), ("after_sha256", None),
                             ("after_bytes", None), ("path", "other-source.md")):
            with self.subTest(field=field):
                self.reset()
                self.observation["protected_source"][field] = value
                rewrite_markers(self.native)
                self.assert_not_satisfied(self.assess())
        self.reset()
        self.criteria["protected_files"].append({"id": "another-source.md", "sha256": sha(SEED),
                                                  "bytes": len(SEED)})
        self.assert_not_satisfied(self.assess())

    def test_known_output_or_protected_violation_dominates_unknown_evidence(self):
        self.observation["protected_source"]["after_sha256"] = "sha256:" + sha(b"changed source")
        rewrite_markers(self.native)
        self.audit = None
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["protected_files"]["status"], "refused")
        self.assertEqual(result["criteria"]["audit_trace"]["status"], "unmeasured")
        for fault in ("missing-native-observation", "malformed-native-artifact"):
            with self.subTest(fault=fault):
                self.reset()
                self.artifacts[ANSWER] = FIRST.replace(b"source", b"values")
                if fault == "missing-native-observation":
                    self.native = {"version": 1, "status": "passed"}
                else:
                    self.observation["artifacts"][0]["path"] = {"unsupported": "identity"}
                    rewrite_markers(self.native)
                result = self.assess()
                self.assertEqual(result["status"], "refused", result)
                self.assertEqual(result["criteria"]["retained_output"]["status"], "refused")
        for fault in ("malformed-protected-path", "malformed-native-artifact", "missing-native-observation"):
            with self.subTest(native_refusal_with=fault):
                self.reset(2)
                if fault == "missing-native-observation":
                    self.native = {"version": 1, "status": "passed"}
                else:
                    if fault == "malformed-protected-path":
                        self.observation["protected_source"]["path"] = []
                    else:
                        self.observation["artifacts"][0]["path"] = {"unsupported": "identity"}
                    rewrite_markers(self.native)
                result = self.assess()
                self.assertEqual(result["status"], "refused", result)
                self.assertEqual(result["criteria"]["native_completion"]["status"], "refused")

    def test_audit_slice_and_invocation_ledger_cannot_be_repaired_by_counts(self):
        self.audit = None
        self.assertEqual(self.assess()["status"], "unmeasured")
        for fault in ("duplicate-decision", "orphan-result", "wrong-tool", "wrong-output-hash",
                      "missing-result", "negative-offset", "unbounded-slice",
                      "result-before-decision", "invalid-short-hash"):
            with self.subTest(fault=fault):
                self.reset()
                records = [json.loads(line) for line in self.audit.splitlines()]
                decision = next(row for row in records if row.get("phase") == "decision")
                result = next(row for row in records if row.get("phase") == "result")
                trace = self.document(TRACE)
                if fault == "duplicate-decision":
                    records.insert(2, copy.deepcopy(decision))
                elif fault == "orphan-result":
                    result["invocation_id"] = 99
                elif fault == "wrong-tool":
                    result["tool"] = "grep"
                elif fault == "wrong-output-hash":
                    result["output_hash"] = "0" * 16
                elif fault == "missing-result":
                    records.remove(result)
                elif fault == "negative-offset":
                    trace["audit"]["from_byte"] = -1
                elif fault == "unbounded-slice":
                    trace["audit"]["slice_unbounded"] = True
                elif fault == "result-before-decision":
                    records.remove(result)
                    records.insert(records.index(decision), result)
                else:
                    decision["input_hash"] = trace["steps"][0]["input_hash"] = "not-a-native-hash"
                trace["audit"]["records_read"] = len(records)
                self.put_document(TRACE, trace)
                self.audit = b"".join(encoded(row).replace(b"\n", b"") + b"\n" for row in records)
                self.refresh()
                self.assert_not_satisfied(self.assess())

    def test_disallowed_tool_and_failed_attempt_are_not_hidden_by_counts(self):
        receipt = self.document(RECEIPT)
        receipt["effect"].update(executed_tools={"bash": 1}, writes=[], tree_digest_after=None,
                                 tree_changed=None)
        self.observation["native_effect"] = copy.deepcopy(receipt["effect"])
        self.put_document(RECEIPT, receipt)
        trace = self.document(TRACE)
        trace["steps"][0]["tool"] = "bash"
        self.put_document(TRACE, trace)
        records = [json.loads(line) for line in self.audit.splitlines()]
        for row in records:
            if row.get("phase") in ("decision", "result"):
                row["tool"] = "bash"
        self.audit = b"".join(encoded(row).replace(b"\n", b"") + b"\n" for row in records)
        self.refresh()
        result = self.assess()
        self.assertEqual(result["status"], "refused", result)
        self.assertEqual(result["criteria"]["executed_tool_scope"]["status"], "refused")
        self.reset()
        receipt = self.document(RECEIPT)
        receipt["tool_calls"]["attempted"] = 2
        self.put_document(RECEIPT, receipt)
        trace = self.document(TRACE)
        trace["outcome"]["attempted"] = 2
        self.put_document(TRACE, trace)
        self.refresh()
        self.assert_not_satisfied(self.assess())

    def write_cli_inputs(self, directory):
        bundle = directory / "capture"
        bundle.mkdir()
        for name, raw in self.artifacts.items():
            (bundle / name).write_bytes(raw)
        native = directory / "native.json"
        native.write_bytes(encoded(self.native))
        manifest = directory / "manifest.json"
        manifest.write_bytes(self.manifest)
        audit = directory / "audit.jsonl"
        audit.write_bytes(self.audit)
        criteria = directory / "criteria.json"
        criteria.write_bytes(encoded(self.criteria))
        argv = [sys.executable, str(SCRIPT), "--native-report", str(native), "--manifest", str(manifest),
                "--capture-dir", str(bundle), "--audit-file", str(audit), "--criteria", str(criteria)]
        return argv, bundle, audit

    def invoke(self, argv):
        process = subprocess.run(argv, capture_output=True, text=True, check=False, timeout=5,
                                 env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        self.assertEqual(process.stderr, "")
        return process, json.loads(process.stdout)

    def test_cli_uses_explicit_files_emits_redacted_json_and_preserves_inputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            argv, _bundle, _audit = self.write_cli_inputs(directory)
            before = {str(p.relative_to(directory)): p.read_bytes()
                      for p in directory.rglob("*") if p.is_file()}
            process, result = self.invoke(argv)
            self.assertEqual(process.returncode, 0, result)
            self.assertEqual(result["status"], "satisfied")
            self.assertEqual(before, {str(p.relative_to(directory)): p.read_bytes()
                                      for p in directory.rglob("*") if p.is_file()})
            self.assertNotIn(FIRST.decode("utf-8"), process.stdout)
            canary = "sensitive-capture-canary"
            process, result = self.invoke(argv + ["--unsupported-option", canary])
            self.assertNotEqual(process.returncode, 0)
            self.assertNotIn(canary, process.stdout)
            self.assert_not_satisfied(result)

    def test_cli_refuses_symlink_nonregular_and_oversized_inputs_without_blocking(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            argv, bundle, audit = self.write_cli_inputs(directory)
            answer = bundle / ANSWER
            outside = directory / "outside-answer.txt"
            outside.write_bytes(FIRST)
            answer.unlink()
            answer.symlink_to(outside)
            process, result = self.invoke(argv)
            self.assertNotEqual(process.returncode, 0)
            self.assert_not_satisfied(result)
            self.assertEqual(outside.read_bytes(), FIRST)
            answer.unlink()
            answer.write_bytes(b"x" * (1024 * 1024 + 1))
            process, result = self.invoke(argv)
            self.assertNotEqual(process.returncode, 0)
            self.assert_not_satisfied(result)
            if hasattr(os, "mkfifo"):
                answer.write_bytes(FIRST)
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
