#!/usr/bin/env python3
"""Build and characterize the pinned full native core on public synthetic bytes.

Requires Python 3.10+, a clean local upstream checkout, and an installed Cargo /
Rust compiler. It installs nothing and contacts no runtime service. Cargo may
need registry access for its locked build. This is consumer characterization,
not producer agreement, task admission, or execution-authority evidence.

The fixed corpus is intentionally synthetic: the probe explicitly emits its
values. Commands have time/output limits, files and fixture counts have limits,
and a failed gate produces a failed report rather than a passing partial run.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time


REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
REPOSITORY = Path(__file__).resolve().parents[1]
PROBE = REPOSITORY / "conformance/native_reader/probe.rs"
MANIFEST = PROBE.parent / "cases.json"
INSPECTOR = REPOSITORY / "scripts/inspect_kc2_binding.py"
MAX_FILE_BYTES = 1024 * 1024
MAX_STREAM_BYTES = 8 * 1024 * 1024
MAX_CASES = 128
EXPECTED_CLASSES = {"shared", "stricter_python", "projection_numeric_domain"}
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
PARSER_REFUSALS = {
    "DOCUMENT_FIELD_TYPE", "DOCUMENT_DIGEST_TYPE", "DOCUMENT_ROOT_TYPE",
    "JSON_DUPLICATE_KEY", "JSON_NONFINITE_NUMBER", "JSON_INVALID_UTF8",
    "JSON_INVALID_UNICODE", "JSON_INVALID", "JSON_NUMBER_RANGE",
}


class Failure(Exception):
    def __init__(self, code, phase):
        super().__init__(code)
        self.code, self.phase = code, phase


def require(condition, code, phase):
    if not condition:
        raise Failure(code, phase)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(raw):
    return "sha256:" + sha256(raw)


def read_bounded(path, limit=MAX_FILE_BYTES):
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    with os.fdopen(descriptor, "rb") as handle:
        require(stat.S_ISREG(os.fstat(handle.fileno()).st_mode),
                "NONREGULAR_INPUT", "input")
        raw = handle.read(limit + 1)
    require(len(raw) <= limit, "INPUT_SIZE_LIMIT", "input")
    return raw


def hash_file(path):
    with Path(path).open("rb") as handle:
        size = os.fstat(handle.fileno()).st_size
        require(stat.S_ISREG(os.fstat(handle.fileno()).st_mode) and size <= 1024**3,
                "ARTIFACT_SIZE_OR_TYPE", "input")
        hasher = hashlib.sha256()
        for block in iter(lambda: handle.read(MAX_FILE_BYTES), b""):
            hasher.update(block)
    return {"bytes": size, "sha256": hasher.hexdigest()}


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "DUPLICATE_REPORT_KEY", "input")
        result[key] = value
    return result


def invalid_constant(_value):
    raise Failure("NONFINITE_REPORT_VALUE", "input")


def load_json(raw):
    return json.loads(raw, object_pairs_hook=strict_object,
                      parse_constant=invalid_constant)


class Runner:
    def __init__(self, args, report):
        self.args, self.report = args, report
        self.environment = os.environ.copy()
        # Use the requested compiler directly; avoid ambient compiler wrappers
        # and custom flags changing this comparison without being recorded.
        self.removed_overrides = [
            name for name in ("RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS",
                              "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER")
            if self.environment.pop(name, None) is not None
        ]
        self.environment.update(
            RUSTC=str(args.rustc), CARGO_TARGET_DIR=str(args.build_dir),
            CARGO_TERM_COLOR="never", GIT_OPTIONAL_LOCKS="0",
        )
        self.replacements = sorted({
            str(args.source_checkout): "<SOURCE_CHECKOUT>",
            str(args.build_dir): "<BUILD_DIR>",
            str(REPOSITORY): "<ARCHITECTURE_CHECKOUT>",
            str(args.cargo): "<CARGO>",
            str(args.rustc): "<RUSTC>",
            str(args.rustc.parent.parent): "<TOOLCHAIN>",
            str(Path(os.environ.get("CARGO_HOME", str(Path.home() / ".cargo")))):
                "<CARGO_HOME>",
            str(REPOSITORY.parent): "<WORKSPACE>",
        }.items(), key=lambda item: len(item[0]), reverse=True)

    def normalize(self, value):
        for source, replacement in self.replacements:
            value = value.replace(source, replacement)
        return value

    def command(self, label, arguments, cwd, raw_input=b"", timeout=60,
                retain_stdout=True):
        arguments = [str(value) for value in arguments]
        record = {
            "label": label,
            "argv": [self.normalize(value) for value in arguments],
            "cwd": self.normalize(str(cwd)),
            "timeout_seconds": timeout,
        }
        self.report["commands"].append(record)
        with tempfile.TemporaryFile() as stdin, tempfile.TemporaryFile() as stdout, \
                tempfile.TemporaryFile() as stderr:
            stdin.write(raw_input)
            stdin.seek(0)
            process = subprocess.Popen(
                arguments, cwd=cwd, env=self.environment,
                stdin=stdin, stdout=stdout, stderr=stderr,
                start_new_session=(os.name == "posix"),
            )
            deadline = time.monotonic() + timeout
            failure = None
            while process.poll() is None:
                if time.monotonic() >= deadline:
                    failure = "COMMAND_TIMEOUT"
                if max(os.fstat(stdout.fileno()).st_size,
                       os.fstat(stderr.fileno()).st_size) > MAX_STREAM_BYTES:
                    failure = "COMMAND_OUTPUT_LIMIT"
                if failure:
                    if os.name == "posix":
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                    else:
                        process.kill()
                    process.wait(timeout=10)
                    break
                try:
                    process.wait(timeout=0.1)
                except subprocess.TimeoutExpired:
                    pass
            stdout.seek(0)
            stderr.seek(0)
            out, err = stdout.read(MAX_STREAM_BYTES + 1), stderr.read(MAX_STREAM_BYTES + 1)
        record["exit_code"] = process.returncode
        record["stdout"] = {
            "bytes": len(out), "sha256": sha256(out),
            "sha256_scope": "captured-original-process-bytes",
            "retained": retain_stdout and len(out) <= MAX_STREAM_BYTES,
        }
        if retain_stdout and len(out) <= MAX_STREAM_BYTES:
            normalized = self.normalize(out.decode("utf-8", errors="replace"))
            record["stdout"].update(
                text=normalized, text_paths_normalized=True,
                normalized_text_sha256=sha256(normalized.encode()),
            )
        record["stderr"] = {
            "bytes": len(err), "sha256": sha256(err),
            "sha256_scope": "captured-original-process-bytes",
            "text": self.normalize(err[:MAX_STREAM_BYTES].decode("utf-8", errors="replace")),
            "text_paths_normalized": True,
        }
        record["stderr"]["normalized_text_sha256"] = sha256(record["stderr"]["text"].encode())
        require(not failure and max(len(out), len(err)) <= MAX_STREAM_BYTES,
                failure or "COMMAND_OUTPUT_LIMIT", label)
        require(process.returncode == 0, "COMMAND_FAILED", label)
        return out

    def source_state(self, label):
        head = self.command(label + "-head", ["git", "rev-parse", "HEAD"],
                            self.args.source_checkout).decode().strip()
        tree = self.command(label + "-tree", ["git", "rev-parse", "HEAD^{tree}"],
                            self.args.source_checkout).decode().strip()
        status = self.command(
            label + "-status",
            ["git", "status", "--porcelain=v1", "--untracked-files=no"],
            self.args.source_checkout,
        )
        state = {"head": head, "tree": tree, "tracked_clean": not status}
        self.report[label] = state
        require(head == REVISION, "SOURCE_REVISION_MISMATCH", label)
        require(not status, "SOURCE_TRACKED_CHANGES", label)
        return state


def subset_failures(expected, observed, path="$"):
    if isinstance(expected, dict):
        if not isinstance(observed, dict):
            return [path]
        failures = []
        for key, value in expected.items():
            if key not in observed:
                failures.append(path + "." + key)
            else:
                failures.extend(subset_failures(value, observed[key], path + "." + key))
        return failures
    return [] if type(expected) is type(observed) and expected == observed else [path]


def scalar_equal(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, float) and left == right == 0:
        return math.copysign(1, left) == math.copysign(1, right)
    return left == right


def projection_differences(left, right, exact_left, exact_right, path="$"):
    """Compare typed values, retaining exact decimal semantics for differences."""
    if type(left) is type(right) and isinstance(left, dict) and left.keys() == right.keys():
        return [difference for key in sorted(left)
                for difference in projection_differences(
                    left[key], right[key], exact_left[key], exact_right[key],
                    path + "/" + key.replace("~", "~0").replace("/", "~1"))]
    if type(left) is type(right) and isinstance(left, list) and len(left) == len(right):
        return [difference for index, (a, b) in enumerate(zip(left, right))
                for difference in projection_differences(
                    a, b, exact_left[index], exact_right[index], path + "/" + str(index))]
    if scalar_equal(left, right):
        return []
    numeric = type(left) in (int, float) and type(right) in (int, float)
    result = {
        "path": path, "kind": "numeric" if numeric else "semantic",
        "python_type": type(left).__name__, "native_type": type(right).__name__,
        "python_value": left, "native_value": right,
    }
    if numeric:
        result.update(
            numeric_value_equal=(left == right),
            original_exact_decimal=str(exact_left),
            rendered_exact_decimal=str(exact_right),
            rendered_decimal_equal=(Decimal(exact_left) == Decimal(exact_right)),
        )
    return [result]


def compare(raw, native, python, inspector):
    native_pass = native["verification"]["status"] == "verified"
    python_pass = python["inspection_status"] == "completed"
    result = {"native_verified": native_pass, "python_completed": python_pass}
    if native_pass and not python_pass:
        codes = [finding["code"] for finding in python["findings"]]
        result.update(
            classification=("stricter_python" if set(codes) & PARSER_REFUSALS
                            else "unexplained_python_refusal"),
            python_refusal_codes=codes,
        )
        return result
    if python_pass and not native_pass:
        result["classification"] = "native_refuses_python_accepts"
        return result
    if not native_pass:
        result["classification"] = "shared"
        result["shared_refusal"] = {
            "native_phase": native["phase"],
            "native_code": native["verification"]["code"],
            "python_codes": [finding["code"] for finding in python["findings"]],
        }
        mapping = {
            "CONTRACT_DIGEST_MALFORMED": {"EXPECTED_DIGEST_MALFORMED"},
            "CONTRACT_DIGEST_MISMATCH": {"DIGEST_MISMATCH"},
            "CONTRACT_UNVERIFIABLE": {"PREIMAGE_BASE64_INVALID", "PREIMAGE_MISSING"},
        }
        if native["verification"]["status"] == "refused":
            codes = set(result["shared_refusal"]["python_codes"])
            result["shared_refusal"]["compatible_reason"] = bool(
                codes & mapping.get(native["verification"]["code"], set()))
        else:
            result["shared_refusal"]["compatible_reason"] = (
                python["byte_integrity"]["status"] == "not_checked"
                and bool(set(result["shared_refusal"]["python_codes"]) & PARSER_REFUSALS))
        if not result["shared_refusal"]["compatible_reason"]:
            result["classification"] = "refusal_reason_mismatch"
        return result

    result["shared_checks"] = {
        "preimage": native["preimage"] == python["byte_integrity"]["preimage"],
        "digest": native["accessors"]["digest"] == python["byte_integrity"]["computed_digest"],
        "allowlist": native["effective_allowlist"] == python["tools"]["allow"],
        "allowlist_source": native["allowlist_source"] == python["tools"]["source"],
        "source_digest_match": native["source_digest_match"] == (python["source_digest_match"] == "pass"),
    }
    original = inspector._parse(raw).get("projection")
    rendered = native["projection"]
    require(isinstance(rendered, str), "PROJECTION_NOT_EMITTED", "comparison")
    if original is None:
        differences = [] if rendered == "" else [{"kind": "semantic", "path": "$"}]
    elif isinstance(original, str):
        differences = [] if rendered == original else [{"kind": "semantic", "path": "$"}]
    else:
        parsed = json.loads(rendered, parse_int=inspector._integer,
                            parse_float=inspector._float)
        exact_original = json.loads(raw, parse_float=Decimal)["projection"]
        exact_rendered = json.loads(rendered, parse_float=Decimal)
        differences = projection_differences(original, parsed, exact_original, exact_rendered)
    result["projection_comparison"] = {
        "typed_values_equal": not differences,
        "differences": differences,
        "native_rendered_text": rendered,
        "python_projection": original,
    }
    if not all(result["shared_checks"].values()):
        result["classification"] = "binding_observation_mismatch"
    elif not differences:
        result["classification"] = "shared"
    elif all(item["kind"] == "numeric" for item in differences):
        result["classification"] = "projection_numeric_domain"
    else:
        result["classification"] = "projection_semantic_mismatch"
    return result


def verify_probe_hashes(raw, native):
    require(native["input"] == {"bytes": len(raw), "sha256": digest(raw)},
            "PROBE_INPUT_HASH_MISMATCH", "comparison")
    if native["verification"]["status"] != "verified":
        return
    rendered = native["projection"].encode("utf-8")
    observation = native["projection_observation"]
    require(observation["value_emitted"] and observation["sha256"] == digest(rendered)
            and observation["utf8_bytes"] == len(rendered),
            "PROBE_PROJECTION_HASH_MISMATCH", "comparison")
    allowlist = native["effective_allowlist"]
    encoded = json.dumps(allowlist, ensure_ascii=False, separators=(",", ":")).encode()
    observation = native["allowlist_observation"]
    require(observation["values_emitted"] and observation["sha256"] == digest(encoded)
            and observation["bytes"] == len(encoded) and observation["count"] == len(allowlist),
            "PROBE_ALLOWLIST_HASH_MISMATCH", "comparison")


def load_corpus():
    raw_manifest = read_bounded(MANIFEST)
    manifest = load_json(raw_manifest)
    require(manifest["version"] == 1 and manifest["reader_revision"] == REVISION,
            "CORPUS_VERSION_MISMATCH", "manifest")
    require("synthetic" in manifest["origin"], "CORPUS_NOT_SYNTHETIC", "manifest")
    require(0 < len(manifest["cases"]) <= MAX_CASES, "CORPUS_SIZE_LIMIT", "manifest")
    ids, fixtures = set(), []
    for oracle in manifest["digest_oracles"]:
        require(digest(oracle["literal_utf8"].encode()) == oracle["sha256"],
                "DIGEST_ORACLE_MISMATCH", "manifest")
    for case in manifest["cases"]:
        require(re.fullmatch(r"[a-z0-9-]{1,80}", case["id"]) and case["id"] not in ids,
                "CORPUS_ID_INVALID", "manifest")
        ids.add(case["id"])
        path = (MANIFEST.parent / case["path"]).resolve()
        require(path.is_relative_to(MANIFEST.parent / "fixtures"),
                "CORPUS_PATH_INVALID", "manifest")
        require(DIGEST.fullmatch(case["expected_digest"])
                and case["comparison_expectation"] in EXPECTED_CLASSES,
                "CORPUS_EXPECTATION_INVALID", "manifest")
        require(case["expected_python_status"] in {"completed", "refused"},
                "CORPUS_PYTHON_EXPECTATION_INVALID", "manifest")
        if case["expected_python_status"] == "refused":
            require(isinstance(case.get("expected_python_refusal_code"), str)
                    and re.fullmatch(r"[A-Z0-9_]{1,80}", case["expected_python_refusal_code"]),
                    "CORPUS_PYTHON_REFUSAL_MISSING", "manifest")
        else:
            require(case.get("expected_python_refusal_code") is None,
                    "CORPUS_PYTHON_REFUSAL_UNEXPECTED", "manifest")
        fixtures.append((case, path, read_bounded(path)))
    return manifest, fixtures, {"bytes": len(raw_manifest), "sha256": sha256(raw_manifest)}


def artifact(messages, target_name, kind):
    candidates = [message for message in messages
                  if message.get("reason") == "compiler-artifact"
                  and message["target"]["name"] == target_name
                  and kind in message["target"]["kind"]]
    require(len(candidates) == 1, "AMBIGUOUS_CARGO_ARTIFACT", "build")
    return candidates[0]


def artifact_path(message, build_dir, executable=False):
    candidates = ([message["executable"]] if executable else
                  [name for name in message["filenames"] if name.endswith(".rlib")])
    require(len(candidates) == 1 and candidates[0], "MISSING_BUILD_ARTIFACT", "build")
    path = Path(candidates[0]).resolve()
    require(path.is_relative_to(build_dir), "ARTIFACT_OUTSIDE_BUILD", "build")
    return path


def input_hashes(source, fixtures):
    paths = {
        "source/Cargo.lock": source / "Cargo.lock",
        "source/Cargo.toml": source / "Cargo.toml",
        "source/rust-toolchain.toml": source / "rust-toolchain.toml",
        "source/crates/core/Cargo.toml": source / "crates/core/Cargo.toml",
        "source/crates/core/src/lib.rs": source / "crates/core/src/lib.rs",
        "source/crates/core/src/contract.rs": source / "crates/core/src/contract.rs",
        "source/crates/core/tests/contract_binding.rs": source / "crates/core/tests/contract_binding.rs",
        "conformance/native_reader/probe.rs": PROBE,
        "conformance/native_reader/cases.json": MANIFEST,
        "scripts/inspect_kc2_binding.py": INSPECTOR,
        "scripts/run_native_reader.py": Path(__file__).resolve(),
    }
    paths.update({str(path.relative_to(REPOSITORY)): path for _, path, _ in fixtures})
    return {name: hash_file(path) for name, path in paths.items()}


def execute(args, report):
    runner = Runner(args, report)
    require(not args.build_dir.is_relative_to(args.source_checkout)
            and not args.report.is_relative_to(args.source_checkout),
            "OUTPUT_INSIDE_UPSTREAM", "invocation")
    args.build_dir.mkdir(parents=True, exist_ok=True)
    runner.source_state("source_before")
    manifest, fixtures, manifest_hash = load_corpus()
    hashes = input_hashes(args.source_checkout, fixtures)
    require(hashes["conformance/native_reader/cases.json"] == manifest_hash,
            "MANIFEST_CHANGED_AFTER_READ", "input")
    for _, path, raw in fixtures:
        require(hashes[str(path.relative_to(REPOSITORY))] ==
                {"bytes": len(raw), "sha256": sha256(raw)},
                "FIXTURE_CHANGED_AFTER_READ", "input")
    report["input_hashes"] = hashes
    report["corpus_origin"] = manifest["origin"]
    report["build_environment"] = {
        "RUSTC": "<RUSTC>", "CARGO_TARGET_DIR": "<BUILD_DIR>",
        "CARGO_TERM_COLOR": "never", "GIT_OPTIONAL_LOCKS": "0",
        "ambient_overrides_removed": runner.removed_overrides,
    }
    report["toolchain"] = {
        "rustc": runner.command("rustc-version", [args.rustc, "--version", "--verbose"],
                               REPOSITORY).decode().strip(),
        "cargo": runner.command("cargo-version", [args.cargo, "--version", "--verbose"],
                               REPOSITORY).decode().strip(),
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
    }
    built = runner.command(
        "build-native-target",
        [args.cargo, "test", "--locked", "-p", "arcana-core", "--test", "contract_binding",
         "--no-run", "--message-format=json"],
        args.source_checkout, timeout=600, retain_stdout=False,
    )
    messages = [load_json(line) for line in built.splitlines() if line.strip()]
    require(any(message.get("reason") == "build-finished" and message.get("success")
                for message in messages), "CARGO_BUILD_NOT_FINISHED", "build")
    core = artifact(messages, "arcana_core", "lib")
    serde_json = artifact(messages, "serde_json", "lib")
    tests = artifact(messages, "contract_binding", "test")
    core_path = artifact_path(core, args.build_dir)
    json_path = artifact_path(serde_json, args.build_dir)
    test_path = artifact_path(tests, args.build_dir, executable=True)
    require(core_path.parent == json_path.parent == test_path.parent,
            "MIXED_BUILD_ARTIFACTS", "build")
    report["native_build"] = {
        "artifacts": [{
            "target": message["target"]["name"],
            "package_id": runner.normalize(message["package_id"]),
            "features": message["features"],
            "profile": message["profile"],
            "path": runner.normalize(str(path)),
            **hash_file(path),
        } for message, path in ((core, core_path), (serde_json, json_path), (tests, test_path))],
        "relevant_dependencies": [{
            "target": message["target"]["name"],
            "package_id": runner.normalize(message["package_id"]),
            "features": message["features"],
        } for message in messages
           if message.get("reason") == "compiler-artifact"
           and "lib" in message["target"]["kind"]
           and message["target"]["name"] in {"serde", "serde_core", "serde_json", "sha2", "base64", "jsonschema"}],
    }
    test_output = runner.command("run-native-tests", [test_path, "--test-threads=1"],
                                 args.source_checkout, timeout=120).decode()
    match = re.search(r"test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored;.*?(\d+) filtered out",
                      test_output)
    require(match is not None, "NATIVE_TEST_RESULT_MISSING", "native-tests")
    counts = dict(zip(("passed", "failed", "ignored", "filtered_out"), map(int, match.groups())))
    report["native_tests"] = {"target": "contract_binding", **counts}
    require(counts == {"passed": 12, "failed": 0, "ignored": 0, "filtered_out": 0},
            "NATIVE_TEST_COUNT_MISMATCH", "native-tests")
    executable = args.build_dir / "native-reader-probe"
    runner.command(
        "compile-probe",
        [args.rustc, "--edition=2021", "-L", "dependency=" + str(core_path.parent),
         "--extern", "arcana_core=" + str(core_path),
         "--extern", "serde_json=" + str(json_path), PROBE, "-o", executable],
        REPOSITORY, timeout=120,
    )
    report["probe_binary"] = hash_file(executable)
    spec = importlib.util.spec_from_file_location("native_comparison_inspector", INSPECTOR)
    inspector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inspector)
    require(inspector.READER_REVISION == REVISION, "INSPECTOR_REVISION_MISMATCH", "comparison")
    report["cases"] = []
    for case, path, raw in fixtures:
        output = runner.command(
            "probe-" + case["id"],
            [executable, "--expected-digest", case["expected_digest"], "--emit-synthetic-values"],
            REPOSITORY, raw_input=raw, timeout=10,
        )
        native = load_json(output)
        require(native["status"] == "observed" and native["reader_revision"] == REVISION,
                "NATIVE_OBSERVATION_MISSING", "comparison")
        verify_probe_hashes(raw, native)
        python = inspector.inspect_contract(raw, case["expected_digest"])
        comparison = compare(raw, native, python, inspector)
        mismatch = subset_failures(case["expected_native"], native)
        python_codes = [finding["code"] for finding in python["findings"]]
        python_matches = (
            python["inspection_status"] == case["expected_python_status"]
            and (case.get("expected_python_refusal_code") is None
                 or case["expected_python_refusal_code"] in python_codes)
        )
        report["cases"].append({
            "id": case["id"], "path": str(path.relative_to(REPOSITORY)),
            "purpose": case["purpose"], "raw_input_bytes": len(raw),
            "raw_input_sha256": sha256(raw), "expected_digest": case["expected_digest"],
            "native_stdout_raw": output.decode(),
            "native_stdout_sha256": sha256(output),
            "native": native, "python_inspection": python,
            "expected_native": case["expected_native"],
            "expected_native_matches": not mismatch,
            "expected_native_mismatch_paths": mismatch,
            "expected_python_status": case["expected_python_status"],
            "expected_python_refusal_code": case.get("expected_python_refusal_code"),
            "expected_python_matches": python_matches,
            "comparison_expectation": case["comparison_expectation"],
            "comparison": comparison,
            "comparison_matches_expectation": comparison["classification"] == case["comparison_expectation"],
        })

    groups = {}
    for case in report["cases"]:
        projection = case["comparison"].get("projection_comparison")
        if projection and type(projection["python_projection"]) in (int, float):
            groups.setdefault(projection["native_rendered_text"], []).append(case)
    report["numeric_collisions"] = [{
        "native_rendered_text": text,
        "case_ids": [case["id"] for case in cases],
        "original_python_values": [
            case["comparison"]["projection_comparison"]["python_projection"] for case in cases],
        "original_values_distinct": True,
    } for text, cases in groups.items()
       if len({(type(case["comparison"]["projection_comparison"]["python_projection"]).__name__,
                repr(case["comparison"]["projection_comparison"]["python_projection"]))
               for case in cases}) > 1]
    runner.source_state("source_after")
    after = input_hashes(args.source_checkout, fixtures)
    report["input_hashes_after"] = after
    report["inputs_unchanged"] = hashes == after
    report["source_unchanged"] = report["source_before"] == report["source_after"]
    report["summary"] = {
        "cases": len(report["cases"]),
        "native_verified": sum(case["native"]["verification"]["status"] == "verified" for case in report["cases"]),
        "native_verification_refused": sum(case["native"]["verification"]["status"] == "refused" for case in report["cases"]),
        "native_deserialization_refused": sum(case["native"]["deserialization"]["status"] == "refused" for case in report["cases"]),
        "python_completed": sum(case["python_inspection"]["inspection_status"] == "completed" for case in report["cases"]),
        "python_refused": sum(case["python_inspection"]["inspection_status"] == "refused" for case in report["cases"]),
        "measured_comparisons": dict(Counter(case["comparison"]["classification"] for case in report["cases"])),
        "native_expectations_matched": sum(case["expected_native_matches"] for case in report["cases"]),
        "python_expectations_matched": sum(case["expected_python_matches"] for case in report["cases"]),
        "comparison_expectations_matched": sum(case["comparison_matches_expectation"] for case in report["cases"]),
        "numeric_collision_groups": len(report["numeric_collisions"]),
    }
    accept_observations(report)


def accept_observations(report):
    """The common acceptance gate; a changed oracle or input cannot pass."""
    require(report["inputs_unchanged"] and report["source_unchanged"],
            "INPUT_CHANGED_DURING_RUN", "final-check")
    require(all(case["expected_native_matches"] and case["expected_python_matches"]
                and case["comparison_matches_expectation"]
                for case in report["cases"]), "OBSERVATION_EXPECTATION_MISMATCH", "final-check")
    report["status"] = "passed"


def write_report(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True,
                          allow_nan=False) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".native-reader-", delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(encoded)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


class ArgumentParser(argparse.ArgumentParser):
    def error(self, _message):
        raise Failure("INVOCATION_ERROR", "invocation")


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    for option in ("source-checkout", "build-dir", "cargo", "rustc", "report"):
        parser.add_argument("--" + option, required=True, type=Path)
    try:
        args = parser.parse_args(argv)
        for key, value in vars(args).items():
            setattr(args, key, value.resolve())
    except (Failure, OSError, RuntimeError, ValueError):
        print(json.dumps({"status": "failed", "failure": {
            "code": "INVOCATION_ERROR", "phase": "invocation"}}))
        return 2
    # Validate before either the run or the common report writer. A rejected
    # destination must never overwrite the input whose protection rejected it.
    if (args.report.suffix != ".json"
            or args.report.is_relative_to(args.source_checkout)
            or args.report.is_relative_to(MANIFEST.parent)
            or args.report in {INSPECTOR, Path(__file__).resolve(), args.cargo, args.rustc}):
        print(json.dumps({"status": "failed", "failure": {
            "code": "REPORT_PATH_INVALID", "phase": "invocation"}}))
        return 2
    report = {
        "version": 1, "status": "failed", "reader_revision": REVISION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "full-upstream-core-native-reader-characterization",
        "commands": [],
        "limits": {"fixture_bytes": MAX_FILE_BYTES, "fixtures": MAX_CASES,
                   "command_stream_bytes": MAX_STREAM_BYTES},
        "producer_reader_agreement": "not_established",
        "execution_authority": "not_assessed",
        "integrated_task": "not_run",
        "live_runtime_effects_performed": False,
    }
    try:
        execute(args, report)
    except Failure as failure:
        report["failure"] = {"code": failure.code, "phase": failure.phase}
    except (OSError, ValueError, KeyError, TypeError, RecursionError, ImportError,
            subprocess.SubprocessError):
        report["failure"] = {"code": "RUNNER_INPUT_OR_IO_ERROR", "phase": "runner"}
    # Preserve post-run source evidence even if a build/probe/expectation gate
    # failed. This cannot promote a failed run to success.
    if report["status"] != "passed" and "source_before" in report and "source_after" not in report:
        try:
            Runner(args, report).source_state("source_after")
            report["source_unchanged"] = report["source_before"] == report["source_after"]
        except (Failure, OSError, ValueError):
            report["source_recheck_failure"] = "SOURCE_AFTER_NOT_ESTABLISHED"
    report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    try:
        write_report(args.report, report)
    except (OSError, ValueError, TypeError):
        print(json.dumps({"status": "failed", "code": "REPORT_UNWRITABLE"}))
        return 2
    print(json.dumps({"status": report["status"], "summary": report.get("summary"),
                      "failure": report.get("failure")}, sort_keys=True))
    return 0 if report["status"] == "passed" else 2


if __name__ == "__main__":
    sys.exit(main())
