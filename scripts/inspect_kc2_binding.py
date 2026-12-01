#!/usr/bin/env python3
"""Inspect a pinned Agent System core contract binding without executing it.

This is a read-only diagnostic, not a KC validator, authority provider, or
implementation of the complete file loader/runtime. Exit 0 means only that
inspection completed and the declared preimage matched the independent expected
digest. The native FileContractSource has additional checks, including matching
the document's own digest; this inspector reports that comparison separately.

Supported source: Arcanada-one/arcana-agent-system, crates/core/src/contract.rs
at READER_REVISION. No canonicalization, remote access, model call, or file write
is performed. Conservative input limits (1 MiB, 64 JSON nesting levels) and
strict JSON parsing are inspector requirements, not claims of native parity.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import math
import os
import re
import stat
import sys
from typing import Any


READER_REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
MAX_DOCUMENT_BYTES = 1024 * 1024
MAX_JSON_DEPTH = 64
DEFAULT_ALLOWLIST = ("read", "grep", "write", "edit")
_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
_REVISION = re.compile(r"[0-9a-f]{40}")
_U64_MAX = (1 << 64) - 1


class _Refusal(ValueError):
    """An input error whose code and detail never contain supplied payloads."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(detail)
        self.code = code
        self.detail = detail


def _safe_value(value: Any, pattern: re.Pattern[str]) -> str | None:
    return value if isinstance(value, str) and pattern.fullmatch(value) else None


def _report(expected_digest: Any, reader_revision: Any) -> dict:
    return {
        "inspection_status": "refused",
        "inspection_scope": "pinned-core-contract-inspection",
        "reader_revision": _safe_value(reader_revision, _REVISION),
        "byte_integrity": {
            "status": "not_checked",
            "preimage": None,
            "expected_digest": _safe_value(expected_digest, _DIGEST),
            "computed_digest": None,
        },
        "source_digest_match": "not_checked",
        "projection": {"kind": "not_checked", "binding": "absent"},
        "tools": {
            "source": "not_checked",
            "allow": [],
            "binding": "not_established",
        },
        "profile_compatibility": "not_established",
        "task_readiness": "not_observed",
        "execution_authority": "not_assessed",
        "live_effects_performed": False,
        "findings": [],
    }


def _finding(report: dict, code: str, detail: str) -> None:
    report["findings"].append({"code": code, "detail": detail})


def _unique_object(pairs: list[tuple[str, Any]]) -> dict:
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise _Refusal("JSON_DUPLICATE_KEY", "Duplicate JSON object keys are refused.")
        result[key] = value
    return result


def _constant(_value: str) -> Any:
    raise _Refusal("JSON_NONFINITE_NUMBER", "Non-finite JSON numbers are refused.")


def _float(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise _Refusal("JSON_NONFINITE_NUMBER", "Non-finite JSON numbers are refused.")
    return result


def _integer(value: str) -> int | float:
    # The pinned serde_json reader represents lexical -0 as a floating-point
    # number, so it cannot deserialize into canonical.length's uint64 field.
    return -0.0 if value == "-0" else int(value)


def _check_tree(value: Any) -> None:
    pending = [(value, 0)]
    while pending:
        current, depth = pending.pop()
        if depth > MAX_JSON_DEPTH:
            raise _Refusal("JSON_DEPTH_LIMIT", "The inspector's JSON nesting limit was exceeded.")
        if isinstance(current, str):
            if any(0xD800 <= ord(char) <= 0xDFFF for char in current):
                raise _Refusal("JSON_INVALID_UNICODE", "Unpaired Unicode surrogates are refused.")
        elif isinstance(current, dict):
            pending.extend((key, depth + 1) for key in current)
            pending.extend((item, depth + 1) for item in current.values())
        elif isinstance(current, list):
            pending.extend((item, depth + 1) for item in current)
        elif type(current) is int:
            try:
                finite = math.isfinite(float(current))
            except OverflowError:
                finite = False
            if not finite:
                raise _Refusal("JSON_NUMBER_RANGE", "A JSON number exceeds the supported range.")


def _parse(raw_json: bytes) -> Any:
    if not isinstance(raw_json, bytes):
        raise _Refusal("INPUT_TYPE", "The document must be supplied as bytes.")
    if len(raw_json) > MAX_DOCUMENT_BYTES:
        raise _Refusal("DOCUMENT_SIZE_LIMIT", "The inspector's 1 MiB document limit was exceeded.")
    try:
        text = raw_json.decode("utf-8", errors="strict")
    except UnicodeError:
        raise _Refusal("JSON_INVALID_UTF8", "The document is not strict UTF-8.") from None
    try:
        document = json.loads(
            text, object_pairs_hook=_unique_object,
            parse_constant=_constant, parse_float=_float, parse_int=_integer,
        )
    except _Refusal:
        raise
    except RecursionError:
        raise _Refusal("JSON_DEPTH_LIMIT", "The inspector's JSON nesting limit was exceeded.") from None
    except (ValueError, OverflowError):
        raise _Refusal("JSON_INVALID", "The document is not supported strict JSON.") from None
    _check_tree(document)
    return document


def _optional_strings(container: dict, fields: tuple[str, ...]) -> None:
    for field in fields:
        value = container.get(field)
        if value is not None and not isinstance(value, str):
            raise _Refusal("DOCUMENT_FIELD_TYPE", "A known optional text field has an invalid type.")


def _native_shape(document: Any) -> None:
    if not isinstance(document, dict):
        raise _Refusal("DOCUMENT_ROOT_TYPE", "The contract document must be a JSON object.")
    if "digest" not in document or not isinstance(document["digest"], str):
        raise _Refusal("DOCUMENT_DIGEST_TYPE", "The document requires a string digest field.")
    _optional_strings(document, ("canonical_bytes", "kc2_revision", "kc2_snapshot"))
    canonical = document.get("canonical")
    if canonical is not None:
        if not isinstance(canonical, dict):
            raise _Refusal("DOCUMENT_FIELD_TYPE", "The canonical block must be an object or null.")
        _optional_strings(canonical, ("rule", "bytes_b64"))
        length = canonical.get("length")
        if length is not None and (type(length) is not int or not 0 <= length <= _U64_MAX):
            raise _Refusal("DOCUMENT_FIELD_TYPE", "The declared length must be a uint64 or null.")
    kc2 = document.get("kc2")
    if kc2 is not None:
        if not isinstance(kc2, dict):
            raise _Refusal("DOCUMENT_FIELD_TYPE", "The KC2 metadata block must be an object or null.")
        _optional_strings(kc2, ("revision", "snapshot", "pin_status"))
    tools = document.get("tools")
    if tools is not None:
        if not isinstance(tools, dict):
            raise _Refusal("DOCUMENT_FIELD_TYPE", "The tool block must be an object or null.")
        allow = tools.get("allow", [])
        if not isinstance(allow, list) or any(not isinstance(item, str) for item in allow):
            raise _Refusal("DOCUMENT_FIELD_TYPE", "The tool allowlist must contain only strings.")


def _preimage(document: dict, report: dict) -> bytes:
    canonical = document.get("canonical") or {}
    encoded = canonical.get("bytes_b64")
    if encoded:
        report["byte_integrity"]["preimage"] = "canonical.bytes_b64"
        try:
            ascii_bytes = encoded.encode("ascii")
            decoded = base64.b64decode(ascii_bytes, validate=True)
            # Rust's STANDARD engine rejects noncanonical padding and trailing
            # pad bits. Python's decoder alone is more permissive for some forms.
            if base64.b64encode(decoded) != ascii_bytes:
                raise ValueError
        except (ValueError, UnicodeError, binascii.Error):
            raise _Refusal("PREIMAGE_BASE64_INVALID", "The preferred preimage is not canonical standard base64.") from None
        return decoded
    raw = document.get("canonical_bytes")
    if raw:
        report["byte_integrity"]["preimage"] = "canonical_bytes"
        return raw.encode("utf-8")
    projection = document.get("projection")
    if isinstance(projection, str) and projection:
        report["byte_integrity"]["preimage"] = "projection"
        return projection.encode("utf-8")
    raise _Refusal("PREIMAGE_MISSING", "No supported nonempty digest preimage was supplied.")


def _projection(document: dict, preimage: bytes) -> dict:
    if "projection" not in document:
        return {"kind": "absent", "binding": "absent"}
    value = document["projection"]
    if value is None:
        return {"kind": "null", "binding": "absent"}
    if isinstance(value, str):
        binding = "absent" if not value else (
            "byte_equal" if value.encode("utf-8") == preimage else "not_established"
        )
        return {"kind": "string", "binding": binding}
    if isinstance(value, bool):
        kind = "boolean"
    elif isinstance(value, dict):
        kind = "object"
    elif isinstance(value, list):
        kind = "array"
    else:
        kind = "number"
    return {"kind": kind, "binding": "not_established"}


def inspect_contract(
    raw_json: bytes, expected_digest: str,
    reader_revision: str = READER_REVISION,
) -> dict:
    """Return a bounded, payload-redacted diagnostic for the pinned core reader.

    Matching bytes establish integrity relative to the supplied expected digest
    only. They do not authenticate that expectation, establish policy binding,
    or authorize a task. Unknown fields are not interpreted as authority.
    """
    report = _report(expected_digest, reader_revision)
    try:
        if reader_revision != READER_REVISION:
            raise _Refusal("READER_UNSUPPORTED", "Only the pinned core reader revision is supported.")
        if report["byte_integrity"]["expected_digest"] is None:
            raise _Refusal("EXPECTED_DIGEST_MALFORMED", "Expected digest must use sha256 and 64 lowercase hex digits.")
        document = _parse(raw_json)
        _native_shape(document)
        report["source_digest_match"] = "pass" if document["digest"] == expected_digest else "fail"
        if report["source_digest_match"] == "fail":
            _finding(report, "DOCUMENT_DECLARED_DIGEST_MISMATCH",
                     "The document's declared digest differs from the expected digest. Core byte inspection may pass; file-loader compatibility is not established.")
        preimage = _preimage(document, report)
        computed = "sha256:" + hashlib.sha256(preimage).hexdigest()
        report["byte_integrity"]["computed_digest"] = computed
        if computed != expected_digest:
            report["byte_integrity"]["status"] = "fail"
            raise _Refusal("DIGEST_MISMATCH", "The selected preimage does not match the independent expected digest.")
        report["byte_integrity"]["status"] = "pass"
        report["projection"] = _projection(document, preimage)
        tools = document.get("tools")
        if tools is None:
            report["tools"].update(source="default-no-shell", allow=sorted(DEFAULT_ALLOWLIST))
            _finding(report, "LEGACY_TOOL_FALLBACK",
                     "The native core derives its legacy tool set when tools is absent or null; this is an observation, not a grant.")
        else:
            report["tools"].update(source="contract", allow=sorted(set(tools.get("allow", []))))
        _finding(report, "TOOLS_BINDING_NOT_ESTABLISHED",
                 "The separately read tool policy has no established binding to the checked preimage in this inspection.")
        binding = report["projection"]["binding"]
        if binding == "byte_equal":
            _finding(report, "PROJECTION_BYTES_EQUAL_ONLY",
                     "The nonempty string projection equals the checked bytes. Equality does not establish profile semantics, provenance, or authorization.")
        elif binding == "absent":
            _finding(report, "PROJECTION_ABSENT", "No non-null, nonempty textual projection was supplied.")
        else:
            _finding(report, "PROJECTION_BINDING_NOT_ESTABLISHED",
                     "Binding the separately supplied projection to the checked bytes requires evidence outside this inspection.")
        _finding(report, "INSPECTION_SCOPE_LIMIT",
                 "Only pinned core byte and tool semantics were inspected. No file-loader admission, profile compatibility, task readiness, authority, or runtime execution is established.")
        report["inspection_status"] = "completed"
    except _Refusal as refusal:
        _finding(report, refusal.code, refusal.detail)
    return report


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise _Refusal("INVOCATION_ERROR", "Invalid invocation; use --help for the required arguments.")


def _read_document(path: str) -> bytes:
    try:
        descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
        with os.fdopen(descriptor, "rb") as handle:
            if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                raise _Refusal("DOCUMENT_FILE_TYPE", "The input must be a regular file.")
            return handle.read(MAX_DOCUMENT_BYTES + 1)
    except _Refusal:
        raise
    except (OSError, ValueError):
        raise _Refusal("DOCUMENT_READ_ERROR", "The document could not be read.") from None


def main(argv=None) -> int:
    parser = _ArgumentParser(
        prog="inspect_kc2_binding.py",
        description=("Read-only inspection of a pinned core contract document. "
                     "Exit 0 means matching byte integrity, not readiness or authorization."),
    )
    parser.add_argument("--document", required=True, help="Local regular JSON file, at most 1 MiB")
    parser.add_argument("--expected-digest", required=True, help="Independent sha256:<64 lowercase hex> expectation")
    parser.add_argument("--reader-revision", default=READER_REVISION, help="Inspected core reader revision (only the pinned revision is supported)")
    args = None
    try:
        args = parser.parse_args(argv)
        report = inspect_contract(_read_document(args.document), args.expected_digest, args.reader_revision)
    except _Refusal as refusal:
        report = _report(
            args.expected_digest if args is not None else None,
            args.reader_revision if args is not None else READER_REVISION,
        )
        _finding(report, refusal.code, refusal.detail)
    except SystemExit as exit_signal:
        # argparse's ordinary help path is the only intentional early exit.
        return 0 if exit_signal.code == 0 else 2
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False))
    return 0 if report["inspection_status"] == "completed" else 2


if __name__ == "__main__":
    sys.exit(main())
