"""Synthetic adversarial checks for the candidate; NOT a native producer test."""
import base64
import contextlib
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

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts" / "check_candidate_projection.py"
spec = importlib.util.spec_from_file_location("check_candidate_projection", SCRIPTS)
check = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = check
spec.loader.exec_module(check)

SECRET = "not-to-print-contract-content-9751"


def make():
    body = {"title": "Review", "priority": 1, "conditions": ["read-only"]}
    manifest = {"snapshot": "example", "included": ["a", "b"]}
    def canon(x):
        return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    raw = canon(body) + canon(manifest)
    expected = "sha256:" + hashlib.sha256(raw).hexdigest()
    record = {"digest": expected, "canonical": {"bytes_b64": base64.b64encode(raw).decode("ascii"), "length": len(raw)},
              "projection": {"body": body, "closure_manifest": manifest}, "tools": {"allow": ["read"]}}
    return record, expected


def encode(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False).encode("utf-8")


class CandidateProjectionTests(unittest.TestCase):
    def inspect(self, rec, exp):
        report = check.inspect(rec if isinstance(rec, bytes) else encode(rec), exp)
        self.assertEqual(report["policy_binding"], "not_established")
        self.assertEqual(report["profile_compatibility"], "not_established")
        self.assertEqual(report["task_readiness"], "not_observed")
        self.assertEqual(report["authority"], "not_assessed")
        self.assertIs(report["live_effects_performed"], False)
        return report

    def test_positive_synthetic_fixture(self):
        record, expected = make()
        verdict = self.inspect(record, expected)
        self.assertEqual(verdict["status"], "candidate_check_passed")
        self.assertEqual(verdict["projection_equivalence"], "byte_equal_under_candidate_rule")
        self.assertEqual(verdict["byte_integrity"], "pass")

    def test_mutated_projection_is_detected_even_when_digest_is_unchanged(self):
        record, expected = make()
        record["projection"]["body"]["priority"] = 2
        verdict = self.inspect(record, expected)
        self.assertEqual(verdict["reason"], "PROJECTION_CANONICAL_MISMATCH")
        self.assertEqual(verdict["byte_integrity"], "pass")
        self.assertEqual(verdict["projection_equivalence"], "mismatch")

    def test_mutated_tools_remain_unassessed(self):
        record, expected = make()
        baseline = self.inspect(record, expected)
        record["tools"] = {"allow": ["read", "bash"]}
        after = self.inspect(record, expected)
        self.assertEqual(baseline, after)
        self.assertEqual(after["policy_binding"], "not_established")

    def test_missing_or_unexpected_projection_refused(self):
        for projection in (None, "text", {}, {"body": {}, "closure_manifest": {}, "extra": 1},
                           {"body": [], "closure_manifest": {}}):
            record, expected = make()
            record["projection"] = projection
            verdict = self.inspect(record, expected)
            self.assertEqual(verdict["status"], "refused")

    def test_mutated_preimage_refused(self):
        record, expected = make()
        record["canonical"]["bytes_b64"] = base64.b64encode(b"different").decode("ascii")
        del record["canonical"]["length"]  # isolate digest failure from length mismatch
        verdict = self.inspect(record, expected)
        self.assertEqual(verdict["reason"], "CANONICAL_DIGEST_MISMATCH")
        self.assertEqual(verdict["byte_integrity"], "mismatch")

    def test_wrong_source_digest_refused_even_with_matching_bytes(self):
        record, expected = make()
        record["digest"] = "sha256:" + "a" * 64
        self.assertEqual(self.inspect(record, expected)["reason"], "DECLARED_DIGEST_MISMATCH")

    def test_length_metadata_is_diagnostic_not_authority(self):
        record, expected = make()
        record["canonical"]["length"] = 0
        self.assertEqual(self.inspect(record, expected)["reason"], "CANONICAL_LENGTH_MISMATCH")
        del record["canonical"]["length"]
        self.assertEqual(self.inspect(record, expected)["status"], "candidate_check_passed")

    def test_invalid_base64_and_fallback_refused(self):
        record, expected = make()
        record["canonical"]["bytes_b64"] = "AB=="
        self.assertEqual(self.inspect(record, expected)["reason"], "INVALID_CANONICAL_BASE64")
        record["canonical"] = None
        self.assertEqual(self.inspect(record, expected)["reason"], "CANONICAL_BYTES_REQUIRED")

    def test_reject_float_negative_zero_duplicates_and_invalid_utf8(self):
        record, expected = make()
        raw = encode(record)
        tests = [
            (raw[:-1] + b',"extra":1.0}', "FLOAT_NOT_SUPPORTED_BY_CANDIDATE"),
            (raw[:-1] + b',"extra":-0}', "NEGATIVE_ZERO_NOT_SUPPORTED"),
            (raw[:-1] + b',"digest":"again"}', "DUPLICATE_JSON_KEY"),
            (raw[:-1] + b',"extra":"\xff"}', "INVALID_UTF8"),
            (raw[:-1] + b',"extra":"\\ud800"}', "INVALID_UNICODE"),
        ]
        for value, want in tests:
            with self.subTest(reason=want):
                self.assertEqual(self.inspect(value, expected)["reason"], want)

    def test_candidate_numeric_evidence_does_not_claim_cross_language_parity(self):
        record, expected = make()
        record["projection"]["body"]["priority"] = 2**80
        self.assertEqual(self.inspect(record, expected)["reason"], "PROJECTION_CANONICAL_MISMATCH")

    def test_literal_integer_and_unicode_vectors_remain_only_candidate_evidence(self):
        # Literal preimages avoid deriving both sides through the implementation
        # under test. Acceptance here does not claim these integers fit a native
        # runtime's number type, nor that escaped text supplies any authority.
        for value in (-(2**63) - 1, -(2**63), 2**64 - 1, 2**64, 2**80):
            with self.subTest(integer=value):
                preimage = ('{"value":' + str(value) + '}{"text":"\\u00e9\\ud83d\\ude80"}').encode("ascii")
                expected = "sha256:" + hashlib.sha256(preimage).hexdigest()
                record = {
                    "digest": expected,
                    "canonical": {"bytes_b64": base64.b64encode(preimage).decode("ascii")},
                    "projection": {"body": {"value": value}, "closure_manifest": {"text": "é🚀"}},
                }
                report = self.inspect(record, expected)
                self.assertEqual(report["status"], "candidate_check_passed")

    def test_integer_conversion_limit_is_distinct_from_invalid_json(self):
        limit = getattr(sys, "get_int_max_str_digits", lambda: 0)()
        if not limit:
            self.skipTest("interpreter integer conversion limit is disabled or unavailable")
        record, expected = make()
        prefix = encode(record)[:-1] + b',"uninterpreted_integer":'
        if len(prefix) + limit + 2 > check.MAX_BYTES:
            self.skipTest("document size limit would precede the integer conversion limit")
        at_limit = prefix + b"1" * limit + b"}"
        over_limit = prefix + b"1" * (limit + 1) + b"}"
        self.assertEqual(self.inspect(at_limit, expected)["status"], "candidate_check_passed")
        report = self.inspect(over_limit, expected)
        self.assertEqual(report["status"], "refused")
        self.assertEqual(report["reason"], "INTEGER_UNSUPPORTED")
        self.assertEqual(report["byte_integrity"], "not_checked")

    def test_wrong_input_types_and_size_limit_are_structured_refusals(self):
        _, expected = make()
        for wrong_type in (None, "not bytes", {}, [], bytearray(b"{}")):
            with self.subTest(type=type(wrong_type).__name__):
                self.assertEqual(check.inspect(wrong_type, expected)["reason"], "INPUT_TYPE")
        self.assertEqual(self.inspect(b" " * (check.MAX_BYTES + 1), expected)["reason"], "INPUT_TOO_LARGE")

    def test_invalid_expected_digest_refused(self):
        record, _ = make()
        self.assertEqual(self.inspect(record, "bad")["reason"], "EXPECTED_DIGEST_INVALID")

    def test_invalid_root_and_depth(self):
        _, expected = make()
        self.assertEqual(self.inspect(b"[]", expected)["reason"], "RESPONSE_NOT_OBJECT")
        oversized = b'{' + b'"x":' + b'['*70 + b'0' + b']'*70 + b'}'
        self.assertEqual(self.inspect(oversized, expected)["reason"], "JSON_DEPTH_LIMIT")

    def test_sensitive_content_is_never_quoted_in_report(self):
        record, expected = make()
        record["projection"]["body"]["note"] = SECRET
        result = self.inspect(record, expected)
        self.assertNotIn(SECRET, json.dumps(result))

    def test_cli_exit_codes_and_read_only_reports(self):
        record, expected = make()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "response.json"
            path.write_bytes(encode(record))
            cmd = [sys.executable, str(SCRIPTS), "--document", str(path), "--expected-digest", expected]
            ok = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertEqual(json.loads(ok.stdout)["status"], "candidate_check_passed")
            record["projection"]["body"]["priority"] = 2
            path.write_bytes(encode(record))
            bad = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(bad.returncode, 2)
            self.assertEqual(json.loads(bad.stdout)["reason"], "PROJECTION_CANONICAL_MISMATCH")

    def test_cli_invalid_arguments_are_redacted_structured_refusals(self):
        _, expected = make()
        commands = [
            ["--document", SECRET, "--expected-digest", expected, "--unexpected", SECRET],
            ["--document", SECRET],
        ]
        for arguments in commands:
            result = subprocess.run([sys.executable, str(SCRIPTS), *arguments], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["reason"], "INVOCATION_ERROR")
            self.assertNotIn(SECRET, result.stdout + result.stderr)
            self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_file_failures_do_not_disclose_paths_or_raise(self):
        _, expected = make()
        with tempfile.TemporaryDirectory() as tmp:
            cases = [
                (str(Path(tmp) / SECRET), "INPUT_UNREADABLE"),
                (str(Path(tmp)), "INPUT_UNREADABLE"),
                (SECRET + "\0invalid", "INPUT_UNREADABLE"),
            ]
            for path, reason in cases:
                with self.subTest(reason=reason), contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()) as error:
                    status = check.main(["--document", path, "--expected-digest", expected])
                self.assertEqual(status, 2)
                self.assertEqual(json.loads(output.getvalue())["reason"], reason)
                self.assertNotIn(SECRET, output.getvalue() + error.getvalue())

    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(os, "O_NONBLOCK"), "nonblocking FIFO unavailable")
    def test_fifo_is_refused_without_waiting_for_a_writer(self):
        _, expected = make()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input-fifo"
            os.mkfifo(path)
            result = subprocess.run(
                [sys.executable, str(SCRIPTS), "--document", str(path), "--expected-digest", expected],
                capture_output=True, text=True, timeout=5, check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["reason"], "INPUT_NOT_REGULAR_FILE")


if __name__ == "__main__":
    unittest.main()
