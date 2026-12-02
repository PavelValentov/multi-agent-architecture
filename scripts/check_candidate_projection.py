#!/usr/bin/env python3
"""Check a narrowly defined *candidate* KC2 response projection against bytes.

Offline, read-only. Neither a producer implementation nor an execution gate:
this independently reconstructs the compact/sorted/ASCII JSON candidate
mentioned in the public KC diagnostic. Do not interpret success as native
producer/reader conformance, tool permission, or task-run authority.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import stat
import sys
from typing import Any

MAX_BYTES = 1024 * 1024
MAX_DEPTH = 64
DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")
RULE = "sorted-keys-compact-ascii-json-concatenated-body-manifest (diagnostic candidate)"


class Refused(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def _object(pairs: list[tuple[str, Any]]) -> dict:
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise Refused("DUPLICATE_JSON_KEY")
        result[key] = value
    return result


def _float(_token: str) -> Any:
    raise Refused("FLOAT_NOT_SUPPORTED_BY_CANDIDATE")


def _int(token: str) -> int:
    if token == "-0":
        raise Refused("NEGATIVE_ZERO_NOT_SUPPORTED")
    try:
        return int(token)
    except ValueError:
        # json.loads supplies a syntactically valid integer token. Python may
        # still refuse exact conversion under its configured digit limit; that
        # is a consumer limitation, not malformed JSON or a profile rule.
        raise Refused("INTEGER_UNSUPPORTED") from None


def _untrusted_json(raw: bytes) -> Any:
    if not isinstance(raw, bytes):
        raise Refused("INPUT_TYPE")
    if len(raw) > MAX_BYTES:
        raise Refused("INPUT_TOO_LARGE")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeError:
        raise Refused("INVALID_UTF8") from None
    try:
        value = json.loads(text, object_pairs_hook=_object,
                           parse_float=_float, parse_int=_int,
                           parse_constant=_float)
    except Refused:
        raise
    except (ValueError, RecursionError, OverflowError):
        raise Refused("INVALID_JSON") from None
    pending = [(value, 0)]
    while pending:
        item, depth = pending.pop()
        if depth > MAX_DEPTH:
            raise Refused("JSON_DEPTH_LIMIT")
        if isinstance(item, str):
            if any(0xD800 <= ord(char) <= 0xDFFF for char in item):
                raise Refused("INVALID_UNICODE")
        elif isinstance(item, dict):
            pending.extend((k, depth + 1) for k in item)
            pending.extend((v, depth + 1) for v in item.values())
        elif isinstance(item, list):
            pending.extend((v, depth + 1) for v in item)
    return value


def _canonical(value: dict) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True, allow_nan=False).encode("ascii")
    except (ValueError, UnicodeError, TypeError, OverflowError):
        raise Refused("CANDIDATE_SERIALIZATION_FAILED") from None


def _report() -> dict:
    return {
        "status": "refused", "check": "candidate-projection-equivalence",
        "candidate_rule": RULE, "byte_integrity": "not_checked",
        "projection_equivalence": "not_checked",
        "policy_binding": "not_established",
        "profile_compatibility": "not_established",
        "task_readiness": "not_observed", "authority": "not_assessed",
        "live_effects_performed": False, "reason": None,
    }


def inspect(raw: bytes, expected_digest: str) -> dict:
    report = _report()
    try:
        if not isinstance(expected_digest, str) or not DIGEST.fullmatch(expected_digest):
            raise Refused("EXPECTED_DIGEST_INVALID")
        record = _untrusted_json(raw)
        if not isinstance(record, dict):
            raise Refused("RESPONSE_NOT_OBJECT")
        if record.get("digest") != expected_digest:
            raise Refused("DECLARED_DIGEST_MISMATCH")
        block = record.get("canonical")
        if not isinstance(block, dict) or not isinstance(block.get("bytes_b64"), str) or not block["bytes_b64"]:
            raise Refused("CANONICAL_BYTES_REQUIRED")
        try:
            encoded = block["bytes_b64"].encode("ascii")
            decoded = base64.b64decode(encoded, validate=True)
            if base64.b64encode(decoded) != encoded:
                raise ValueError("noncanonical base64")
        except (UnicodeError, binascii.Error, ValueError):
            raise Refused("INVALID_CANONICAL_BASE64") from None
        if "length" in block:
            if type(block["length"]) is not int or block["length"] != len(decoded):
                raise Refused("CANONICAL_LENGTH_MISMATCH")
        computed = "sha256:" + hashlib.sha256(decoded).hexdigest()
        if computed != expected_digest:
            report["byte_integrity"] = "mismatch"
            raise Refused("CANONICAL_DIGEST_MISMATCH")
        report["byte_integrity"] = "pass"
        projection = record.get("projection")
        if not isinstance(projection, dict) or set(projection) != {"body", "closure_manifest"}:
            raise Refused("PROJECTION_SHAPE_UNSUPPORTED")
        body = projection["body"]
        manifest = projection["closure_manifest"]
        if not isinstance(body, dict) or not isinstance(manifest, dict):
            raise Refused("CANONICAL_HALVES_NOT_OBJECTS")
        reconstructed = _canonical(body) + _canonical(manifest)
        if reconstructed != decoded:
            report["projection_equivalence"] = "mismatch"
            raise Refused("PROJECTION_CANONICAL_MISMATCH")
        report["projection_equivalence"] = "byte_equal_under_candidate_rule"
        report["status"] = "candidate_check_passed"
    except Refused as exc:
        report["reason"] = exc.code
    return report


def _read(path: str) -> bytes:
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise Refused("INPUT_NOT_REGULAR_FILE")
            return stream.read(MAX_BYTES + 1)
    except Refused:
        raise
    except (OSError, ValueError):
        raise Refused("INPUT_UNREADABLE") from None


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        # argparse's default error includes supplied arguments. Keep malformed
        # invocations as payload-redacted reports, like malformed documents.
        raise Refused("INVOCATION_ERROR")


def main(argv: list[str] | None = None) -> int:
    parser = _ArgumentParser(
        prog="check_candidate_projection.py",
        description="Offline candidate KC2 projection check; never an execution grant",
    )
    parser.add_argument("--document", required=True, help="local JSON response, <=1 MiB")
    parser.add_argument("--expected-digest", required=True, help="independent sha256:<64 lower hex>")
    try:
        args = parser.parse_args(argv)
        report = inspect(_read(args.document), args.expected_digest)
    except Refused as exc:
        report = _report()
        report["reason"] = exc.code
    except SystemExit as exc:
        # Help is the only intentional early exit from argparse.
        return 0 if exc.code == 0 else 2
    print(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False))
    return 0 if report["status"] == "candidate_check_passed" else 2


if __name__ == "__main__":
    sys.exit(main())
