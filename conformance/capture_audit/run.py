#!/usr/bin/env python3
"""Measure isolated audit retention against the previous published capture.

Reuses the frozen source/process guards of the existing native output runner.
The caller owns the single canonical source checkout and build-cache lease.
Tests use scripted connectors and loopback fixtures, never live task authority.
"""

from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import stat
import sys
import tempfile


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
ARCHITECTURE = ROOT.parent.parent
SUPPORT = ARCHITECTURE / "conformance/read_only_output/run.py"
SUPPORT_SHA256 = "982a9004cbaaa59262a6121f3815812139e185159d8ebb5c09de65bb6d6f595c"
REGRESSION_FILE = "crates/cli/src/work_item/capture_audit_regression.rs"
REGRESSION = "work_item::capture::audit_regression::prepare_reserves_measured_empty_audit_before_execution"
FAILURE_MARKER = "CAPTURE_AUDIT_PREEXECUTION_LOG_MISSING"
spec = importlib.util.spec_from_file_location("capture_audit_source_guards", SUPPORT)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def isolated_environment(args, directory):
    env = {
        "PATH": str(args.cargo.parent) + os.pathsep + "/usr/bin:/bin", "LANG": "C.UTF-8",
        "RUSTC": str(args.rustc), "RUSTFMT": str(args.cargo.parent / "rustfmt"),
        "CARGO_TARGET_DIR": str(args.build_dir), "CARGO_TERM_COLOR": "never",
        "CARGO_HOME": str(Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo")).resolve()),
        "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.fsmonitor", "GIT_CONFIG_VALUE_0": "false",
    }
    for kind in ("CONFIG", "DATA", "CACHE", "STATE"):
        location = directory / kind.lower()
        location.mkdir()
        env["XDG_" + kind + "_HOME"] = str(location)
    return env


def prepare_profile(args, record):
    manifest, patch, _ = guard.load_inputs(args, record)
    entries = guard.head_entries(args.source_checkout, record)
    modes = {}
    for name, row in manifest["files"].items():
        path = guard.safe_file(args.source_checkout, name)
        if row["before_blob"] is None:
            guard.require(name not in entries and not path.exists(), "NEW_SOURCE_ALREADY_EXISTS")
            modes[name] = 0o755 if row["mode"] == "100755" else 0o644
        else:
            guard.require(entries.get(name) == (row["mode"], row["before_blob"]), "BASE_ENTRY_MISMATCH")
            modes[name] = stat.S_IMODE(path.stat().st_mode)
    index = guard.file_hash(args.source_checkout / ".git/index")
    record["source_before"] = guard.source_state(args, manifest, entries, (), index, modes, record)
    return manifest, patch, entries, index, modes


def build_regression_library(args, env, phase):
    code, _, _ = guard.observation("clean-cli-package", [args.cargo, "clean", "-p", "arcana-agent"],
                                    args.source_checkout, env, phase)
    guard.require(code == 0, "CLI_CLEAN_FAILED")
    command = [args.cargo, "test", "--locked", "--offline", "-p", "arcana-agent", "--lib",
               "--no-run", "--message-format=json"]
    code, out, _ = guard.observation("build-regression-library", command, args.source_checkout, env, phase)
    guard.require(code == 0, "BASELINE_LIBRARY_BUILD_FAILED")
    messages = [json.loads(line) for line in out.splitlines() if line.strip()]
    guard.require(any(m.get("reason") == "build-finished" and m.get("success") for m in messages),
                  "BASELINE_BUILD_NOT_FINISHED")
    candidates = [m for m in messages if m.get("reason") == "compiler-artifact" and m.get("executable")
                  and m["target"]["name"] == "arcana_cli" and m["profile"]["test"]]
    guard.require(len(candidates) == 1, "BASELINE_LIBRARY_AMBIGUOUS")
    artifact = candidates[0]
    executable = Path(artifact["executable"]).resolve()
    guard.require(executable.is_relative_to(args.build_dir) and executable.is_file(), "EXECUTABLE_OUTSIDE_BUILD")
    guard.require(Path(artifact["manifest_path"]).resolve() == args.source_checkout / "crates/cli/Cargo.toml",
                  "EXECUTABLE_SOURCE_MISMATCH")
    phase["executable"] = {"path": str(executable), "sha256": guard.file_hash(executable),
                           "bytes": executable.stat().st_size, "target": "arcana_cli",
                           "features": artifact["features"], "profile": artifact["profile"]}
    return executable


def baseline_regression(args, env, record):
    manifest, patch, entries, index, modes = prepare_profile(args, record)
    selected = tuple(manifest["files"])
    phase = {"id": "audit-regression-on-published-v1", "expected": "named assertion failure"}
    record["phase"] = phase
    applied = False
    with tempfile.TemporaryDirectory(prefix="capture-audit-baseline-") as temporary:
        frozen = Path(temporary) / "baseline.patch"
        frozen.write_bytes(patch)
        frozen.chmod(0o400)
        try:
            guard.git(args.source_checkout, phase, "apply", "--check", "--whitespace=error-all", str(frozen))
            applied = True
            guard.git(args.source_checkout, phase, "apply", "--whitespace=error-all", str(frozen))
            before = guard.source_state(args, manifest, entries, selected, index, modes, phase)
            phase["source_before_build"] = before
            executable = build_regression_library(args, env, phase)
            guard.require(guard.source_state(args, manifest, entries, selected, index, modes, phase) == before,
                          "BASELINE_SOURCE_CHANGED_DURING_BUILD")
            selection = [executable, REGRESSION, "--exact"]
            code, listed, _ = guard.observation("list-audit-baseline", [*selection, "--list", "--format", "terse"],
                                                args.source_checkout, env, phase)
            names = [line[:-6] for line in listed.decode().splitlines() if line.endswith(": test")]
            guard.require(code == 0 and names == [REGRESSION], "BASELINE_REGRESSION_SELECTION_INVALID")
            code, out, err = guard.observation("native-audit-baseline", [*selection, "--nocapture", "--test-threads=1"],
                                                args.source_checkout, env, phase)
            counts = guard.test_counts(out)
            phase["test"] = {"name": REGRESSION, "exit_code": code, **counts}
            guard.require(code != 0 and counts["failed"] == 1 and
                          counts["passed"] == counts["ignored"] == counts["measured"] == 0 and
                          FAILURE_MARKER.encode() in out + err, "EXPECTED_AUDIT_REGRESSION_NOT_OBSERVED")
            guard.require(guard.file_hash(executable) == phase["executable"]["sha256"], "EXECUTABLE_CHANGED")
            phase["source_after_checks"] = guard.source_state(args, manifest, entries, selected, index, modes, phase)
            guard.require(phase["source_after_checks"] == before, "BASELINE_SOURCE_CHANGED_DURING_TEST")
            phase["expected_failure_observed"] = True
        finally:
            if applied:
                guard.require(guard.CHILDREN_QUIESCENT, "CHILD_CLEANUP_UNCONFIRMED")
                guard.source_state(args, manifest, entries, selected, index, modes, phase)
                guard.require(frozen.read_bytes() == patch, "FROZEN_PATCH_CHANGED")
                guard.git(args.source_checkout, phase, "apply", "--reverse", "--check", str(frozen))
                guard.git(args.source_checkout, phase, "apply", "--reverse", str(frozen))
                restored = guard.source_state(args, manifest, entries, (), index, modes, phase)
                guard.require(restored == record["source_before"], "BASELINE_RESTORATION_MISMATCH")
                record["source_after"] = restored
                record["restoration"] = "exact main bytes, modes and index restored by reversing only the frozen patch"
    record["status"] = "passed"


def legacy_trace_checks(args, env, phase, executables):
    executable = executables["arcana_cli"]
    expected_hash = phase["executables"]["arcana_cli"]["sha256"]
    guard.require(guard.file_hash(executable) == expected_hash, "EXECUTABLE_CHANGED")
    selected = [executable, "learning_trace::"]
    code, listed, _ = guard.observation("list-legacy-learning-trace", [*selected, "--list", "--format", "terse"],
                                        args.source_checkout, env, phase)
    names = [line[:-6] for line in listed.decode().splitlines() if line.endswith(": test")]
    guard.require(code == 0 and names and len(names) == len(set(names)), "LEGACY_TRACE_SELECTION_INVALID")
    code, out, _ = guard.observation("native-legacy-learning-trace", [*selected, "--nocapture", "--test-threads=1"],
                                     args.source_checkout, env, phase)
    counts = guard.test_counts(out)
    passed = code == 0 and counts["failed"] == 0 and counts["passed"] > 0 and counts["measured"] == 0
    passed = passed and sum(counts[k] for k in ("passed", "failed", "ignored")) == len(names)
    phase["native_tests"].append({"suite": "arcana_cli", "filter": "learning_trace::", "exact": False,
                                   "test_names": names, "exit_code": code, "check_passed": passed, **counts})
    guard.require(guard.file_hash(executable) == expected_hash, "EXECUTABLE_CHANGED")
    return [] if passed else ["LEGACY_TRACE_TESTS_FAILED"]


def candidate_phase(args, env, record, *, lint_only=False):
    manifest, patch, entries, index, modes = prepare_profile(args, record)
    selected = tuple(manifest["files"])
    phase = {"id": "scoped-clippy" if lint_only else "full-audit-capture-proposal"}
    record["phases"] = [phase]
    applied = False
    with tempfile.TemporaryDirectory(prefix="capture-audit-candidate-") as temporary:
        frozen = Path(temporary) / "candidate.patch"
        frozen.write_bytes(patch)
        frozen.chmod(0o400)
        try:
            guard.git(args.source_checkout, phase, "apply", "--check", "--whitespace=error-all", str(frozen))
            applied = True
            guard.git(args.source_checkout, phase, "apply", "--whitespace=error-all", str(frozen))
            before = guard.source_state(args, manifest, entries, selected, index, modes, phase)
            phase["source_before_build"] = before
            if lint_only:
                code, _, _ = guard.observation("clippy-cli-no-deps", [args.cargo, "clippy", "--locked", "--offline",
                    "-p", "arcana-agent", "--no-deps", "--lib", "--tests", "--", "-D", "warnings"],
                    args.source_checkout, env, phase)
                phase["lint_exit_code"] = code
                failures = [] if code == 0 else ["SCOPED_CLIPPY_FAILED"]
            else:
                executables = guard.build(args, env, phase, False)
                guard.require(guard.source_state(args, manifest, entries, selected, index, modes, phase) == before,
                              "CANDIDATE_SOURCE_CHANGED_DURING_BUILD")
                failures = guard.native_tests(args, env, phase, executables, manifest, False)
                failures.extend(legacy_trace_checks(args, env, phase, executables))
                rows = [row for row in phase["native_tests"] if row["suite"] == "arcana_cli" and row["filter"] == "work_item::"]
                guard.require(len(rows) == 1 and rows[0]["test_names"].count(REGRESSION) == 1 and rows[0]["check_passed"],
                              "CANDIDATE_REGRESSION_NOT_SELECTED")
                streams = [row["stdout"]["utf8"] for row in phase["commands"] if row["label"] == "native-arcana_cli-work_item::"]
                guard.require(len(streams) == 1 and len(re.findall(r"^test " + re.escape(REGRESSION) + r" \.\.\. ok$",
                              streams[0], re.MULTILINE)) == 1, "CANDIDATE_REGRESSION_NOT_OBSERVED_PASSING")
                phase["named_baseline_regression_passed"] = True
                code, _, _ = guard.observation("format-check", [args.cargo, "fmt", "--all", "--", "--check"],
                                                args.source_checkout, env, phase)
                if code:
                    failures.append("FORMAT_CHECK_FAILED")
            phase["source_after_checks"] = guard.source_state(args, manifest, entries, selected, index, modes, phase)
            guard.require(phase["source_after_checks"] == before, "CANDIDATE_SOURCE_CHANGED_DURING_CHECKS")
            guard.require(not failures, "; ".join(failures))
            phase["checks_passed"] = True
        finally:
            if applied:
                guard.require(guard.CHILDREN_QUIESCENT, "CHILD_CLEANUP_UNCONFIRMED")
                guard.source_state(args, manifest, entries, selected, index, modes, phase)
                guard.require(frozen.read_bytes() == patch, "FROZEN_PATCH_CHANGED")
                guard.git(args.source_checkout, phase, "apply", "--reverse", "--check", str(frozen))
                guard.git(args.source_checkout, phase, "apply", "--reverse", str(frozen))
                restored = guard.source_state(args, manifest, entries, (), index, modes, phase)
                guard.require(restored == record["source_before"], "CANDIDATE_RESTORATION_MISMATCH")
                record["source_after"] = restored
                record["restoration"] = "exact main bytes, modes and index restored by reversing only the frozen patch"
    record["status"] = "passed"


def run(args, report):
    guard.require(guard.file_hash(SUPPORT) == SUPPORT_SHA256, "SOURCE_GUARD_IMPLEMENTATION_CHANGED")
    guard.require(os.name == "posix", "PROCESS_GROUP_PLATFORM_UNSUPPORTED")
    guard.require(not any(name in os.environ for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                                        "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES")),
                  "AMBIENT_GIT_CONTEXT_UNSUPPORTED")
    source = args.source_checkout
    guard.require((source / ".git").is_dir() and not (source / ".git").is_symlink(), "CANONICAL_CHECKOUT_REQUIRED")
    guard.require(Path(guard.git(source, report, "rev-parse", "--show-toplevel").decode().strip()).resolve() == source,
                  "SOURCE_ROOT_MISMATCH")
    guard.require(guard.git(source, report, "rev-parse", "--show-object-format").strip() == b"sha1", "GIT_FORMAT_UNSUPPORTED")
    baseline_args = copy.copy(args)
    baseline_args.manifest = ROOT / "baseline-manifest.json"
    baseline_args.patch = ROOT / "baseline-regression.patch"
    baseline_args.manifest_sha256 = args.baseline_manifest_sha256
    baseline_manifest = json.loads(baseline_args.manifest.read_bytes())
    candidate_manifest = json.loads(args.manifest.read_bytes())
    guard.require(baseline_manifest["files"][REGRESSION_FILE]["after_sha256"] ==
                  candidate_manifest["files"][REGRESSION_FILE]["after_sha256"], "REGRESSION_BYTES_DIFFER")
    report["runner_sha256"] = guard.file_hash(Path(__file__))
    report["source_guard_sha256"] = SUPPORT_SHA256
    report["environment"] = {"strategy": "allowlisted toolchain and isolated XDG directories",
        "model_credentials_inherited": False, "proxy_variables_inherited": False,
        "compiler_wrappers_or_flags_inherited": False, "cargo_network": "--locked --offline",
        "cache_lease": "exclusive canonical source and build cache for this invocation",
        "process_scope": "reviewed child process groups; no hostile setsid escape guarantee"}
    args.build_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="capture-audit-env-") as temporary:
        env = isolated_environment(args, Path(temporary))
        for label, argv, marker in (
            ("rustc-version", [args.rustc, "--version", "--verbose"], b"rustc 1.89.0"),
            ("cargo-version", [args.cargo, "--version", "--verbose"], b"cargo 1.89.0"),
            ("rustfmt-version", [args.cargo.parent / "rustfmt", "--version"], b"rustfmt"),
        ):
            code, out, _ = guard.observation(label, argv, source, env, report, timeout=60)
            guard.require(code == 0 and marker in out, "TOOLCHAIN_VERSION_MISMATCH")
        if not args.lint_only:
            report["baseline"] = {"status": "failed", "source_proposal": "ed52ef7b12c610007b3e7d55d4dabce15ebc154b"}
            baseline_regression(baseline_args, env, report["baseline"])
        candidate = report["candidate"] = {"status": "failed"}
        candidate_phase(args, env, candidate, lint_only=args.lint_only)
    profiles = [(args, report["candidate"])]
    if not args.lint_only:
        profiles.append((baseline_args, report["baseline"]))
    for profile_args, record in profiles:
        guard.require(guard.file_hash(profile_args.manifest) == record["inputs"]["manifest_sha256"] and
                      guard.file_hash(profile_args.patch) == record["inputs"]["manifest"]["patch_sha256"],
                      "RETAINED_PROFILE_INPUT_CHANGED")
    guard.require(guard.file_hash(Path(__file__)) == report["runner_sha256"] and
                  guard.file_hash(SUPPORT) == SUPPORT_SHA256, "RUNNER_CHANGED_DURING_MEASUREMENT")
    report["status"] = "passed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-checkout", type=Path, required=True)
    parser.add_argument("--cargo", type=Path, required=True)
    parser.add_argument("--rustc", type=Path)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=ROOT / "manifest.json")
    parser.add_argument("--patch", type=Path, default=ROOT / "upstream-proposal.patch")
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--baseline-manifest-sha256", required=True)
    parser.add_argument("--lint-only", action="store_true", help="record scoped CLI Clippy separately from native tests")
    args = parser.parse_args(argv)
    args.rustc = args.rustc or args.cargo.parent / "rustc"
    for field in ("source_checkout", "cargo", "rustc", "build_dir", "output", "manifest", "patch"):
        setattr(args, field, getattr(args, field).resolve())
    guard.require(args.output.parent == ROOT and re.fullmatch(r"results-[a-zA-Z0-9_.-]+\.json", args.output.name)
                  and not args.output.exists(), "OUTPUT_MUST_BE_NEW_RETAINED_REPORT")
    guard.require(args.source_checkout != ARCHITECTURE and not args.source_checkout.is_relative_to(ARCHITECTURE)
                  and not ARCHITECTURE.is_relative_to(args.source_checkout), "SOURCE_CHECKOUT_OVERLAP")
    guard.require(all(not args.build_dir.is_relative_to(root) and not root.is_relative_to(args.build_dir)
                      for root in (args.source_checkout, ARCHITECTURE)), "BUILD_SOURCE_OVERLAP")
    guard.require(all(re.fullmatch(r"[0-9a-f]{64}", pin) for pin in
                      (args.manifest_sha256, args.baseline_manifest_sha256)), "MANIFEST_PIN_INVALID")
    report = {"version": 1, "status": "failed", "started_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "scoped CLI Clippy; dependencies excluded; not full workspace CI" if args.lint_only else
                       "native local audit isolation and retention; scripted connectors; no real task authority or acceptance"}

    def interrupted(_signal, _frame):
        raise KeyboardInterrupt("INTERRUPTED")

    signal.signal(signal.SIGTERM, interrupted)
    try:
        run(args, report)
    except BaseException as error:
        report["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": report["status"], "failure": report.get("failure"), "report": str(args.output)}))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
