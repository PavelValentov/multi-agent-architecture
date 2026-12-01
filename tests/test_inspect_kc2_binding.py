"""Independent behavioral checks for the bounded KC2 document inspector.

Source basis: arcana-agent-system contract.rs at
6df7a605e608c68e031e5d11323b29e70058c4bf. These tests exercise the local Python
inspector, not the Rust runtime, a live authority provider, or a KC integration.

The paired mutations are the important regression cases: the selected preimage
can stay unchanged while the model projection or top-level tools change. A
matching hash must never be reported as proof of those semantic bindings.
Strict JSON rejection and redacted diagnostics are local inspector requirements.
"""

import base64
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOL_PATH = ROOT / "scripts" / "inspect_kc2_binding.py"
READER_REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
PREIMAGE = b"fixture: inspect the public read-only documentation boundary"
TEXT = PREIMAGE.decode("utf-8")
SECRET_MARKER = "fixture-sensitive-payload-do-not-disclose-7419"


def digest(value):
    """Compute fixture expectations independently with the standard hash API."""
    return "sha256:" + hashlib.sha256(value).hexdigest()


EXPECTED = digest(PREIMAGE)


def encode(document):
    return json.dumps(document, ensure_ascii=True, allow_nan=False).encode("utf-8")


def document(**updates):
    value = {"digest": EXPECTED, "canonical_bytes": TEXT, "projection": TEXT}
    value.update(updates)
    return value


spec = importlib.util.spec_from_file_location("kc2_inspection_under_test", TOOL_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError("Cannot load the repository inspection tool")
inspector = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = inspector
spec.loader.exec_module(inspector)


class ReportAssertions(unittest.TestCase):
    def check_limits(self, report):
        self.assertIn(report["inspection_status"], {"completed", "refused"})
        self.assertIn(report["byte_integrity"]["status"], {"pass", "fail", "not_checked"})
        self.assertIn(report["projection"]["binding"], {"byte_equal", "not_established", "absent"})
        self.assertEqual(report["tools"]["binding"], "not_established")
        self.assertEqual(report["profile_compatibility"], "not_established")
        self.assertEqual(report["task_readiness"], "not_observed")
        self.assertEqual(report["execution_authority"], "not_assessed")
        self.assertIs(report["live_effects_performed"], False)
        self.assertIsInstance(report["findings"], list)
        for finding in report["findings"]:
            self.assertIsInstance(finding["code"], str)
            self.assertIsInstance(finding["detail"], str)
        json.dumps(report, allow_nan=False)

    def inspect(self, value, expected=EXPECTED, **kwargs):
        raw = value if isinstance(value, bytes) else encode(value)
        report = inspector.inspect_contract(raw, expected, **kwargs)
        self.check_limits(report)
        return report

    def check_complete(self, report, route, expected=EXPECTED):
        self.assertEqual(report["inspection_status"], "completed")
        self.assertEqual(report["byte_integrity"]["status"], "pass")
        self.assertEqual(report["byte_integrity"]["preimage"], route)
        self.assertEqual(report["byte_integrity"]["expected_digest"], expected)
        self.assertEqual(report["byte_integrity"]["computed_digest"], expected)

    def check_refused(self, report):
        self.assertEqual(report["inspection_status"], "refused")
        self.assertNotEqual(report["byte_integrity"]["status"], "pass")
        self.assertTrue(report["findings"])


class IntegrityAndMeaningTests(ReportAssertions):
    def test_supported_reader_is_pinned(self):
        self.assertEqual(inspector.READER_REVISION, READER_REVISION)

    def test_plain_preimage_has_only_byte_integrity(self):
        report = self.inspect(document())
        self.check_complete(report, "canonical_bytes")
        self.assertEqual(report["projection"], {"kind": "string", "binding": "byte_equal"})

    def test_projection_mutation_can_preserve_preimage_hash(self):
        original = document()
        changed = deepcopy(original)
        changed["projection"] = "a different instruction not committed by the selected bytes"
        before = self.inspect(original)
        after = self.inspect(changed)
        self.check_complete(before, "canonical_bytes")
        self.check_complete(after, "canonical_bytes")
        self.assertEqual(before["byte_integrity"], after["byte_integrity"])
        self.assertEqual(before["projection"]["binding"], "byte_equal")
        self.assertEqual(after["projection"]["binding"], "not_established")

    def test_tool_mutation_can_preserve_preimage_hash(self):
        original = document(tools={"allow": ["read"]})
        changed = deepcopy(original)
        changed["tools"] = {"allow": ["grep"]}
        before = self.inspect(original)
        after = self.inspect(changed)
        self.check_complete(before, "canonical_bytes")
        self.check_complete(after, "canonical_bytes")
        self.assertEqual(before["byte_integrity"], after["byte_integrity"])
        self.assertEqual(before["tools"]["allow"], ["read"])
        self.assertEqual(after["tools"]["allow"], ["grep"])
        self.assertEqual(before["tools"]["binding"], "not_established")
        self.assertEqual(after["tools"]["binding"], "not_established")

    def test_document_self_claim_cannot_replace_external_expected_digest(self):
        report = self.inspect(document(), expected=digest(b"a different work item"))
        self.check_refused(report)
        self.assertEqual(report["byte_integrity"]["status"], "fail")
        self.assertEqual(report["byte_integrity"]["computed_digest"], EXPECTED)

    def test_core_hash_match_does_not_hide_source_declaration_mismatch(self):
        report = self.inspect(document(digest=digest(b"different response declaration")))
        self.check_complete(report, "canonical_bytes")
        self.assertEqual(report["source_digest_match"], "fail")
        self.assertIn("DOCUMENT_DECLARED_DIGEST_MISMATCH", {v["code"] for v in report["findings"]})

    def test_object_projection_is_not_a_canonicalization_rule(self):
        value = {"body": {"instruction": "read only"}, "closure_manifest": []}
        report = self.inspect(document(projection=value))
        self.check_complete(report, "canonical_bytes")
        self.assertEqual(report["projection"], {"kind": "object", "binding": "not_established"})
        object_only = {"digest": EXPECTED, "projection": value}
        unhashable = self.inspect(object_only)
        self.check_refused(unhashable)
        self.assertEqual(unhashable["byte_integrity"]["status"], "not_checked")
        self.assertIsNone(unhashable["byte_integrity"]["computed_digest"])

    def test_empty_absent_and_null_projection_are_not_supplied_meaning(self):
        for projection in (None, ""):
            with self.subTest(projection=projection):
                report = self.inspect(document(projection=projection))
                self.check_complete(report, "canonical_bytes")
                self.assertEqual(report["projection"]["binding"], "absent")
        value = document()
        del value["projection"]
        report = self.inspect(value)
        self.check_complete(report, "canonical_bytes")
        self.assertEqual(report["projection"], {"kind": "absent", "binding": "absent"})

    def test_other_projection_values_are_not_hashed_as_serialized_json(self):
        for projection, kind in ((["read"], "array"), (1, "number"), (True, "boolean")):
            with self.subTest(kind=kind):
                report = self.inspect(document(projection=projection))
                self.check_complete(report, "canonical_bytes")
                self.assertEqual(report["projection"], {"kind": kind, "binding": "not_established"})
                unhashable = self.inspect({"digest": EXPECTED, "projection": projection})
                self.check_refused(unhashable)
                self.assertIsNone(unhashable["byte_integrity"]["computed_digest"])


class PreimageSelectionTests(ReportAssertions):
    def test_base64_takes_precedence_over_plain_and_projection(self):
        value = document(
            canonical={"bytes_b64": base64.b64encode(PREIMAGE).decode("ascii")},
            canonical_bytes="different plain text",
            projection="different projection",
        )
        report = self.inspect(value)
        self.check_complete(report, "canonical.bytes_b64")
        self.assertEqual(report["projection"]["binding"], "not_established")

    def test_nonempty_plain_takes_precedence_over_projection(self):
        report = self.inspect(document(projection="different projection"))
        self.check_complete(report, "canonical_bytes")

    def test_projection_text_is_last_preimage_fallback(self):
        report = self.inspect({"digest": EXPECTED, "projection": TEXT})
        self.check_complete(report, "projection")
        self.assertEqual(report["projection"]["binding"], "byte_equal")

    def test_empty_or_null_preferred_fields_allow_fallback(self):
        variants = [
            document(canonical={"bytes_b64": ""}),
            document(canonical={"bytes_b64": None}),
            document(canonical=None),
            document(canonical={}),
        ]
        for value in variants:
            with self.subTest(canonical=value["canonical"]):
                self.check_complete(self.inspect(value), "canonical_bytes")
        for plain in (None, ""):
            with self.subTest(plain=plain):
                self.check_complete(self.inspect(document(canonical_bytes=plain)), "projection")

    def test_invalid_nonempty_preferred_base64_never_falls_back(self):
        for bad in ("@@@", "a", "Zg", "Zg===", "Z g==", "AB=="):
            with self.subTest(base64=bad):
                report = self.inspect(document(canonical={"bytes_b64": bad}))
                self.check_refused(report)
                self.assertIsNone(report["byte_integrity"]["computed_digest"])

    def test_valid_preferred_bytes_with_wrong_hash_never_fall_back(self):
        value = document(canonical={"bytes_b64": base64.b64encode(b"different bytes").decode("ascii")})
        report = self.inspect(value)
        self.check_refused(report)
        self.assertEqual(report["byte_integrity"]["status"], "fail")
        self.assertEqual(report["byte_integrity"]["preimage"], "canonical.bytes_b64")
        self.assertEqual(report["byte_integrity"]["computed_digest"], digest(b"different bytes"))

    def test_base64_preimage_is_arbitrary_bytes_not_a_text_roundtrip(self):
        raw = b"\x00\xff\x80\r\n"
        value = document(canonical={"bytes_b64": base64.b64encode(raw).decode("ascii")})
        report = self.inspect(value, expected=digest(raw))
        self.check_complete(report, "canonical.bytes_b64", expected=digest(raw))
        self.assertEqual(report["projection"]["binding"], "not_established")

    def test_canonical_rule_and_length_do_not_replace_the_hash(self):
        value = document(canonical={
            "bytes_b64": base64.b64encode(PREIMAGE).decode("ascii"),
            "rule": "untrusted rule assertion",
            "length": 0,
        })
        self.check_complete(self.inspect(value), "canonical.bytes_b64")

    def test_missing_all_nonempty_preimages_is_unverifiable(self):
        empty_digest = digest(b"")
        value = {"digest": empty_digest, "canonical": {"bytes_b64": ""}, "canonical_bytes": "", "projection": ""}
        report = self.inspect(value, expected=empty_digest)
        self.check_refused(report)
        self.assertIsNone(report["byte_integrity"]["computed_digest"])


class ToolAndShapeTests(ReportAssertions):
    def test_missing_and_null_tools_report_the_observed_legacy_fallback(self):
        for value in (document(), document(tools=None)):
            with self.subTest(value=value.get("tools", "missing")):
                report = self.inspect(value)
                self.check_complete(report, "canonical_bytes")
                self.assertEqual(report["tools"]["source"], "default-no-shell")
                self.assertEqual(report["tools"]["allow"], ["edit", "grep", "read", "write"])

    def test_explicit_empty_tools_does_not_activate_the_fallback(self):
        for tools in ({}, {"allow": []}):
            with self.subTest(tools=tools):
                report = self.inspect(document(tools=tools))
                self.check_complete(report, "canonical_bytes")
                self.assertEqual(report["tools"]["source"], "contract")
                self.assertEqual(report["tools"]["allow"], [])

    def test_allowlist_is_unique_and_sorted_without_granting_authority(self):
        report = self.inspect(document(tools={"allow": ["read", "grep", "read"]}))
        self.check_complete(report, "canonical_bytes")
        self.assertEqual(report["tools"]["source"], "contract")
        self.assertEqual(report["tools"]["allow"], ["grep", "read"])

    def test_invalid_native_field_types_refuse_even_with_valid_preimage(self):
        variants = [
            {"digest": None}, {"digest": 1}, {"canonical_bytes": 2},
            {"canonical": []}, {"canonical": {"bytes_b64": 3}},
            {"canonical": {"rule": False}}, {"canonical": {"length": -1}},
            {"canonical": {"length": True}}, {"canonical": {"length": 1.0}},
            {"canonical": {"length": 2 ** 64}},
            {"kc2": []}, {"kc2": {"revision": 1}}, {"kc2": {"snapshot": []}},
            {"kc2": {"pin_status": False}}, {"kc2_revision": 1}, {"kc2_snapshot": {}},
            {"tools": []}, {"tools": {"allow": None}}, {"tools": {"allow": "read"}},
            {"tools": {"allow": ["read", 1]}},
        ]
        for updates in variants:
            with self.subTest(updates=updates):
                self.check_refused(self.inspect(document(**updates)))
        value = document()
        del value["digest"]
        self.check_refused(self.inspect(value))

    def test_nullable_metadata_and_maximum_u64_are_not_authority(self):
        value = document(
            canonical={"bytes_b64": None, "rule": None, "length": 2 ** 64 - 1},
            kc2={"revision": None, "snapshot": None, "pin_status": None},
            kc2_revision=None,
            kc2_snapshot=None,
        )
        self.check_complete(self.inspect(value), "canonical_bytes")

    def test_lexical_negative_zero_is_not_a_uint64_length(self):
        # json.dumps(-0) emits 0; preserve the raw token to exercise the parser.
        # serde_json 1.0.151 parses -0 as floating-point -0.0, not an integer.
        ordinary_zero = encode(document(canonical={"length": 0}))
        negative_zero = ordinary_zero.replace(b'"length": 0', b'"length": -0', 1)
        self.assertNotEqual(ordinary_zero, negative_zero)
        self.check_complete(self.inspect(ordinary_zero), "canonical_bytes")
        report = self.inspect(negative_zero)
        self.check_refused(report)
        self.assertEqual(report["byte_integrity"]["status"], "not_checked")
        self.assertIsNone(report["byte_integrity"]["computed_digest"])


class ParserAndDisclosureTests(ReportAssertions):
    def test_invalid_expected_digest_is_not_normalized_or_echoed(self):
        for expected in ("", "sha256:abc", EXPECTED.upper(), EXPECTED + " ", "sha256:" + "z" * 64, SECRET_MARKER):
            with self.subTest(digest_shape=expected[:7]):
                report = self.inspect(document(), expected=expected)
                self.check_refused(report)
                self.assertNotIn(SECRET_MARKER, json.dumps(report))

    def test_unrecognized_reader_revision_refuses(self):
        for revision in ("0" * 40, "main", SECRET_MARKER):
            with self.subTest(revision_shape=len(revision)):
                report = self.inspect(document(), reader_revision=revision)
                self.check_refused(report)
                self.assertNotIn(SECRET_MARKER, json.dumps(report))

    def test_duplicate_keys_are_rejected_including_nested_objects(self):
        prefix = encode(document())[:-1]
        for suffix in (
            b',"digest":' + json.dumps(EXPECTED).encode("ascii") + b'}',
            b',"extra":{"body":1,"body":2}}',
            b',"extra":{"same":1,"same":2}}',
            b',"extra":{"a":1,"\\u0061":2}}',
        ):
            with self.subTest(suffix=suffix):
                self.check_refused(self.inspect(prefix + suffix))

    def test_nonfinite_numbers_are_rejected_including_ignored_fields(self):
        for token in (b"NaN", b"Infinity", b"-Infinity", b"1e999"):
            raw = encode(document())[:-1] + b',"extra":' + token + b'}'
            with self.subTest(token=token):
                self.check_refused(self.inspect(raw))

    def test_invalid_utf8_and_unpaired_surrogates_refuse_without_tracebacks(self):
        prefix = encode(document())[:-1]
        bad_values = [
            b',"extra":"\xff"}',
            b',"extra":"\\ud800"}',
            b',"extra":"\\udfff"}',
            b',"\\ud800":"value"}',
        ]
        for suffix in bad_values:
            with self.subTest(suffix=suffix):
                self.check_refused(self.inspect(prefix + suffix))

    def test_valid_unicode_is_hashed_as_utf8_bytes(self):
        text = "read-only note: Ω and \U0001f9ed"
        expected = digest(text.encode("utf-8"))
        report = self.inspect({"digest": expected, "projection": text}, expected=expected)
        self.check_complete(report, "projection", expected=expected)

    def test_nonobject_or_malformed_json_refuses(self):
        for raw in (b"[]", b"null", b"1", b'"text"', b"{", b"{} {}", b""):
            with self.subTest(raw=raw):
                self.check_refused(self.inspect(raw))

    def test_oversized_document_refuses(self):
        raw = encode(document(extra="x" * (1024 * 1024)))
        self.check_refused(self.inspect(raw))

    def test_sensitive_payload_never_appears_in_success_or_error_reports(self):
        raw_secret = SECRET_MARKER.encode("utf-8")
        success = document(
            digest=digest(raw_secret), canonical_bytes=SECRET_MARKER,
            projection=SECRET_MARKER, extra={"untrusted_note": SECRET_MARKER},
        )
        valid_report = self.inspect(success, expected=digest(raw_secret))
        self.check_complete(valid_report, "canonical_bytes", expected=digest(raw_secret))
        malformed = document(canonical={"bytes_b64": SECRET_MARKER})
        malformed_type = document(kc2={"revision": [SECRET_MARKER]})
        malformed_json = ('{"' + SECRET_MARKER + '":').encode("utf-8")
        reports = [valid_report, self.inspect(malformed), self.inspect(malformed_type), self.inspect(malformed_json)]
        for report in reports:
            with self.subTest(status=report["inspection_status"]):
                self.assertNotIn(SECRET_MARKER, json.dumps(report))


class CommandLineTests(ReportAssertions):
    def run_cli(self, path, expected=EXPECTED, *extra):
        return subprocess.run(
            [sys.executable, str(TOOL_PATH), "--document", str(path),
             "--expected-digest", expected, *extra],
            cwd=ROOT, capture_output=True, text=True, timeout=10, check=False,
        )

    def test_cli_completed_inspection_is_not_authority(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.json"
            path.write_bytes(encode(document()))
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.check_limits(report)
        self.check_complete(report, "canonical_bytes")

    def test_cli_mismatch_returns_two_with_a_structured_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.json"
            path.write_bytes(encode(document()))
            result = self.run_cli(path, digest(b"wrong expected preimage"))
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.check_limits(report)
        self.check_refused(report)
        self.assertEqual(report["byte_integrity"]["status"], "fail")

    def test_cli_missing_file_does_not_disclose_path_or_traceback(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli(Path(directory) / (SECRET_MARKER + ".json"))
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.check_limits(report)
        self.check_refused(report)
        self.assertNotIn(SECRET_MARKER, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_cli_unknown_reader_revision_refuses(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.json"
            path.write_bytes(encode(document()))
            result = self.run_cli(path, EXPECTED, "--reader-revision", "0" * 40)
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.check_limits(report)
        self.check_refused(report)

    def test_cli_malformed_payload_does_not_leak_sensitive_content(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.json"
            path.write_bytes(encode(document(canonical={"bytes_b64": SECRET_MARKER})))
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 2)
        report = json.loads(result.stdout)
        self.check_limits(report)
        self.check_refused(report)
        self.assertNotIn(SECRET_MARKER, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_cli_requires_an_independent_expected_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.json"
            path.write_bytes(encode(document()))
            result = subprocess.run(
                [sys.executable, str(TOOL_PATH), "--document", str(path)],
                cwd=ROOT, capture_output=True, text=True, timeout=10, check=False,
            )
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(TEXT, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
