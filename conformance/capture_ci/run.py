#!/usr/bin/env python3
"""Verify the capture test repair on a new exact tree with Rust 1.100.1.

Reuses frozen native and source/process guards without rewriting their reports.
The caller owns the single canonical checkout and build/cache lease. This local
component measurement is not full CI, change admission or a new reader profile.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import sys
import tempfile


sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
ARCHITECTURE = ROOT.parent.parent
AUDIT_RUNNER = ARCHITECTURE / "conformance/capture_audit/run.py"
AUDIT_RUNNER_SHA256 = "f92194febc1aa32cf8035841c27c8870c536383a86fdd2f2060048adfa3b87f8"
SOURCE_GUARD = ARCHITECTURE / "conformance/read_only_output/run.py"
SOURCE_GUARD_SHA256 = "982a9004cbaaa59262a6121f3815812139e185159d8ebb5c09de65bb6d6f595c"
CI_CLIPPY = "cargo clippy --workspace --all-targets -- -D warnings"
SPAWN_TESTS = frozenset((
    "api_route_cannot_spawn",
    "gate_detects_aliases_multiline_and_comments_without_false_hits",
    "migration_set_does_not_gain_members",
    "spawn_inventory_matches_the_pinned_classification",
))


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def file_hash(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load_support():
    # Check both implementations before executing either imported module.
    require(file_hash(AUDIT_RUNNER) == AUDIT_RUNNER_SHA256, "AUDIT_RUNNER_CHANGED")
    require(file_hash(SOURCE_GUARD) == SOURCE_GUARD_SHA256, "SOURCE_GUARD_CHANGED")
    spec = importlib.util.spec_from_file_location("capture_ci_frozen_audit", AUDIT_RUNNER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def spawn_gate(args, env, phase, guard):
    row = phase["spawn_gate"] = {"status": "failed"}
    argv = [args.cargo, "test", "--locked", "--offline", "-p", "arcana-execution-boundary",
            "--test", "spawn_gate", "--no-run", "--message-format=json"]
    code, out, _ = guard.observation("build-spawn-gate", argv, args.source_checkout, env, phase)
    guard.require(code == 0, "SPAWN_GATE_BUILD_FAILED")
    messages = [json.loads(line) for line in out.splitlines() if line.strip()]
    guard.require(any(m.get("reason") == "build-finished" and m.get("success") for m in messages),
                  "SPAWN_GATE_BUILD_NOT_FINISHED")
    artifacts = [m for m in messages if m.get("reason") == "compiler-artifact"
                 and m.get("executable") and m["target"]["name"] == "spawn_gate"
                 and m["profile"]["test"]]
    guard.require(len(artifacts) == 1, "SPAWN_GATE_ARTIFACT_AMBIGUOUS")
    artifact = artifacts[0]
    executable = Path(artifact["executable"]).resolve()
    guard.require(executable.is_relative_to(args.build_dir) and executable.is_file(),
                  "SPAWN_GATE_EXECUTABLE_OUTSIDE_BUILD")
    guard.require(Path(artifact["manifest_path"]).resolve() ==
                  args.source_checkout / "crates/execution-boundary/Cargo.toml",
                  "SPAWN_GATE_EXECUTABLE_SOURCE_MISMATCH")
    executable_hash = guard.file_hash(executable)
    row["executable"] = {"path": str(executable), "sha256": executable_hash,
                         "bytes": executable.stat().st_size, "features": artifact["features"],
                         "profile": artifact["profile"], "package_id": artifact["package_id"]}
    code, out, _ = guard.observation("list-spawn-gate", [executable, "--list", "--format", "terse"],
                                     args.source_checkout, env, phase)
    names = [line[:-6] for line in out.decode().splitlines() if line.endswith(": test")]
    row["test_names"] = names
    guard.require(code == 0 and len(names) == len(SPAWN_TESTS) and set(names) == SPAWN_TESTS,
                  "SPAWN_GATE_SELECTION_MISMATCH")
    code, out, _ = guard.observation("native-spawn-gate",
        [executable, "--nocapture", "--test-threads=1"], args.source_checkout, env, phase)
    row.update(exit_code=code, **guard.test_counts(out))
    guard.require(guard.file_hash(executable) == executable_hash, "SPAWN_GATE_EXECUTABLE_CHANGED")
    row["executable_unchanged_during_tests"] = True
    guard.require(code == 0 and row["passed"] == len(SPAWN_TESTS)
                  and all(row[name] == 0 for name in ("failed", "ignored", "measured", "filtered_out")),
                  "SPAWN_GATE_TEST_FAILED")
    row["status"] = "passed"


def gate_phase(args, env, record, audit):
    guard = audit.guard
    manifest, patch, entries, index, modes = audit.prepare_profile(args, record)
    selected = tuple(manifest["files"])
    phase = {"id": "spawn-gate-clippy-and-env-declaration"}
    record["phases"] = [phase]
    applied = False
    with tempfile.TemporaryDirectory(prefix="capture-ci-gates-") as temporary:
        frozen = Path(temporary) / "candidate.patch"
        frozen.write_bytes(patch)
        frozen.chmod(0o400)
        try:
            guard.git(args.source_checkout, phase, "apply", "--check", "--whitespace=error-all", str(frozen))
            applied = True
            guard.git(args.source_checkout, phase, "apply", "--whitespace=error-all", str(frozen))
            before = guard.source_state(args, manifest, entries, selected, index, modes, phase)
            phase["source_before_build"] = before
            workflow = args.source_checkout / ".github/workflows/ci.yml"
            guard.require(workflow.read_text().count("run: " + CI_CLIPPY) == 1,
                          "UPSTREAM_CLIPPY_COMMAND_CHANGED")
            phase["ci_reference"] = {
                "path": ".github/workflows/ci.yml", "sha256": guard.file_hash(workflow),
                "command": CI_CLIPPY,
                "local_difference": "adds --locked --offline; same workspace, targets and denied warnings",
            }
            failures = []
            try:
                spawn_gate(args, env, phase, guard)
            except (guard.Refusal, ValueError) as error:
                phase.setdefault("spawn_gate", {})["failure"] = str(error)
                failures.append("SPAWN_GATE_FAILED: " + str(error))
            guard.require(guard.CHILDREN_QUIESCENT, "CHILD_CLEANUP_UNCONFIRMED")
            guard.require(guard.source_state(args, manifest, entries, selected, index, modes, phase) == before,
                          "SOURCE_CHANGED_DURING_SPAWN_GATE")
            code, _, _ = guard.observation("clippy-workspace-all-targets",
                [args.cargo, "clippy", "--locked", "--offline", "--workspace", "--all-targets",
                 "--", "-D", "warnings"], args.source_checkout, env, phase)
            phase["clippy"] = {"status": "passed" if code == 0 else "failed", "exit_code": code}
            if code:
                failures.append("WORKSPACE_CLIPPY_FAILED")
            guard.require(guard.source_state(args, manifest, entries, selected, index, modes, phase) == before,
                          "SOURCE_CHANGED_DURING_CLIPPY")
            declaration_check = args.source_checkout / "dev-tools/check-env-declared.py"
            phase["env_declaration_source_sha256"] = guard.file_hash(declaration_check)
            code, _, _ = guard.observation("environment-declaration",
                [sys.executable, declaration_check], args.source_checkout, env, phase)
            phase["env_declaration"] = {"status": "passed" if code == 0 else "failed", "exit_code": code}
            if code:
                failures.append("ENVIRONMENT_DECLARATION_FAILED")
            phase["source_after_checks"] = guard.source_state(
                args, manifest, entries, selected, index, modes, phase)
            guard.require(phase["source_after_checks"] == before, "SOURCE_CHANGED_DURING_GATES")
            phase["failures"] = failures
            guard.require(not failures, "; ".join(failures))
            phase["checks_passed"] = True
        except BaseException as error:
            phase["failure"] = str(error) or type(error).__name__
            raise
        finally:
            if applied:
                try:
                    guard.require(guard.CHILDREN_QUIESCENT, "CHILD_CLEANUP_UNCONFIRMED")
                    guard.source_state(args, manifest, entries, selected, index, modes, phase)
                    guard.require(frozen.read_bytes() == patch, "FROZEN_PATCH_CHANGED")
                    guard.git(args.source_checkout, phase, "apply", "--reverse", "--check", str(frozen))
                    guard.git(args.source_checkout, phase, "apply", "--reverse", str(frozen))
                    restored = guard.source_state(args, manifest, entries, (), index, modes, phase)
                    guard.require(restored == record["source_before"], "GATE_RESTORATION_MISMATCH")
                    record["source_after"] = restored
                    record["restoration"] = "exact main bytes, modes and index restored by reversing only the frozen patch"
                except BaseException as error:
                    record["restoration"] = "refused or failed; preserved source for inspection; no broad reset"
                    record["restoration_failure"] = str(error) or type(error).__name__
                    raise
    record["status"] = "passed"


def run(args, report):
    audit = load_support()
    guard = audit.guard
    report.update(runner_sha256=guard.file_hash(Path(__file__)),
                  native_runner_sha256=AUDIT_RUNNER_SHA256, source_guard_sha256=SOURCE_GUARD_SHA256)
    guard.require(os.name == "posix", "PROCESS_GROUP_PLATFORM_UNSUPPORTED")
    guard.require(not any(name in os.environ for name in (
        "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES")), "AMBIENT_GIT_CONTEXT_UNSUPPORTED")
    source = args.source_checkout
    guard.require((source / ".git").is_dir() and not (source / ".git").is_symlink(),
                  "CANONICAL_CHECKOUT_REQUIRED")
    guard.require(Path(guard.git(source, report, "rev-parse", "--show-toplevel").decode().strip()).resolve()
                  == source, "SOURCE_ROOT_MISMATCH")
    guard.require(guard.git(source, report, "rev-parse", "--show-object-format").strip() == b"sha1",
                  "GIT_FORMAT_UNSUPPORTED")
    report["toolchain_files"] = {name: guard.file_hash(args.cargo.parent / name)
        for name in ("cargo", "rustc", "rustfmt", "cargo-clippy", "clippy-driver")}
    report["python"] = {"path": sys.executable, "version": sys.version,
                        "sha256": guard.file_hash(Path(sys.executable))}
    report["baseline_control"] = {
        "status": "not_rerun",
        "historical_report": "conformance/capture_audit/results-2026-12-04-lint-fix.json",
        "scope": "the original named red control remains historical evidence for its original tree",
    }
    report["environment"] = {
        "strategy": "allowlisted toolchain, explicit Cargo cache and isolated XDG directories",
        "model_credentials_inherited": False, "proxy_variables_inherited": False,
        "compiler_wrappers_or_flags_inherited": False, "cargo_network": "--locked --offline",
        "cargo_build_jobs": 2, "cache_lease": "caller owns exclusive canonical source and build/cache lease",
        "process_scope": "reviewed child process groups; no hostile setsid escape guarantee",
    }
    args.build_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="capture-ci-env-") as temporary:
        env = audit.isolated_environment(args, Path(temporary))
        env["CARGO_HOME"] = str(args.cargo_home)
        env["CARGO_BUILD_JOBS"] = "2"
        for label, argv, expected in (
            ("rustc-version", [args.rustc, "--version", "--verbose"], "rustc 1.100.1 "),
            ("cargo-version", [args.cargo, "--version", "--verbose"], "cargo 1.100.1 "),
            ("rustfmt-version", [args.cargo.parent / "rustfmt", "--version"], "rustfmt "),
        ):
            code, out, _ = guard.observation(label, argv, source, env, report, timeout=60)
            lines = out.decode().splitlines()
            guard.require(code == 0 and lines and lines[0].startswith(expected),
                          "TOOLCHAIN_VERSION_MISMATCH")
        failures = []
        for key, operation in (("candidate", audit.candidate_phase),
                               ("gates", lambda a, e, r: gate_phase(a, e, r, audit))):
            record = report[key] = {"status": "failed"}
            try:
                operation(args, env, record)
            except Exception as error:
                record["failure"] = type(error).__name__ + ": " + str(error)
                failures.append(key + ": " + record["failure"])
                # A failed check may be followed by other checks only after
                # the existing strict guards establish exact restoration.
                guard.require(guard.CHILDREN_QUIESCENT and record.get("source_before")
                              and record.get("source_after") == record["source_before"],
                              "PHASE_RESTORATION_UNCONFIRMED: " + key)
    for key in ("candidate", "gates"):
        inputs = report[key]["inputs"]
        guard.require(guard.file_hash(args.manifest) == inputs["manifest_sha256"]
                      and guard.file_hash(args.patch) == inputs["manifest"]["patch_sha256"],
                      "RETAINED_PROFILE_INPUT_CHANGED")
    guard.require(guard.file_hash(Path(__file__)) == report["runner_sha256"]
                  and guard.file_hash(AUDIT_RUNNER) == AUDIT_RUNNER_SHA256
                  and guard.file_hash(SOURCE_GUARD) == SOURCE_GUARD_SHA256,
                  "RUNNER_CHANGED_DURING_MEASUREMENT")
    guard.require(all(guard.file_hash(args.cargo.parent / name) == digest
                      for name, digest in report["toolchain_files"].items()), "TOOLCHAIN_CHANGED")
    guard.require(guard.file_hash(Path(sys.executable)) == report["python"]["sha256"], "PYTHON_CHANGED")
    report["failures"] = failures
    guard.require(not failures, "; ".join(failures))
    report["status"] = "passed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-checkout", type=Path, required=True)
    parser.add_argument("--cargo", type=Path, required=True)
    parser.add_argument("--rustc", type=Path)
    parser.add_argument("--cargo-home", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=ROOT / "manifest.json")
    parser.add_argument("--patch", type=Path, default=ROOT / "upstream-proposal.patch")
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args(argv)
    require(not args.output.is_symlink(), "OUTPUT_PATH_SYMLINK")
    args.rustc = args.rustc or args.cargo.parent / "rustc"
    for field in ("source_checkout", "cargo", "rustc", "cargo_home", "build_dir", "output", "manifest", "patch"):
        setattr(args, field, getattr(args, field).resolve())
    require(args.output.parent == ROOT and re.fullmatch(r"results-[a-zA-Z0-9_.-]+\.json", args.output.name)
            and not args.output.exists(), "OUTPUT_MUST_BE_NEW_RETAINED_REPORT")
    require(args.manifest.parent == ROOT and args.patch.parent == ROOT, "PROFILE_INPUTS_OUTSIDE_PACKAGE")
    require(re.fullmatch(r"[0-9a-f]{64}", args.manifest_sha256), "MANIFEST_PIN_INVALID")
    require(args.cargo.name == "cargo" and args.rustc == args.cargo.parent / "rustc", "TOOLCHAIN_PATH_MISMATCH")
    require(args.cargo_home.is_dir(), "CARGO_CACHE_MISSING")
    require(all(not a.is_relative_to(b) and not b.is_relative_to(a)
                for a, b in ((args.source_checkout, ARCHITECTURE),
                             (args.build_dir, ARCHITECTURE), (args.build_dir, args.source_checkout),
                             (args.cargo_home, ARCHITECTURE), (args.cargo_home, args.source_checkout),
                             (args.cargo_home, args.build_dir),
                             (args.cargo.parent, ARCHITECTURE), (args.cargo.parent, args.source_checkout),
                             (args.cargo.parent, args.build_dir), (args.cargo.parent, args.cargo_home))),
            "SOURCE_TOOLCHAIN_OR_CACHE_PATH_OVERLAP")
    report = {"version": 1, "status": "failed", "started_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "native capture tests, spawn inventory, workspace Clippy and environment declarations; not full CI or task acceptance",
              "reader_qualification": "existing finite v1/v2 pins are unchanged; this new tree is not automatically admitted"}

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
