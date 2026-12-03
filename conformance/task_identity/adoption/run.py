#!/usr/bin/env python3
"""Measure the upstream identity regression before and after the adoption patch.

Uses the single baseline checkout under an exclusive source/build lease. Each
phase restores only its exact owned diff; unexpected changes are preserved.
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
import stat
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
ARCHITECTURE = ROOT.parents[2]
PATCH = ROOT / "upstream-adoption.patch"
MANIFEST = ROOT / "manifest.json"
PATCH_HASH = "b6677ecaf8cb60ac4250ca3c268a3246402dc16a7046efc6ca88aaea72ebbc20"
MANIFEST_HASH = "982016035d511b60ef6f89894d21a5da515b9bc049a1cc32ca96f962a3c5b8ec"
TEST_FILE = "crates/cli/tests/run_work_item.rs"
SUITES = ("run_work_item", "run_work_item_readiness")
EXPECTED_GREEN = {"run_work_item": (7, 0, 0, 0, 0), "run_work_item_readiness": (11, 0, 1, 0, 0)}

# These historical helpers are read-only inputs; their original reports and
# six-line patch are not rewritten by this adoption experiment.
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("identity_guard_helper", ROOT.parent / "run_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
base = guard.base
require = base.require
command = guard.command
git = guard.git


def git_object(kind, raw):
    return hashlib.sha1(kind.encode() + b" " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def source_tree(source, changed_files):
    """Compute the actual tracked tree without changing Git's index or objects."""
    entries = {}
    for row in git(source, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
        if not row:
            continue
        metadata, path = row.split(b"\t", 1)
        mode, _kind, oid = metadata.decode().split()
        name = path.decode()
        if name in changed_files:
            oid = git_object("blob", (source / name).read_bytes())
        node = entries
        parts = name.split("/")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = (mode, oid)

    def digest(node):
        records = []
        for name, value in sorted(node.items(), key=lambda pair: (
                pair[0] + ("/" if isinstance(pair[1], dict) else "")).encode()):
            mode, oid = ("40000", digest(value)) if isinstance(value, dict) else value
            records.append(mode.encode() + b" " + name.encode() + b"\0" + bytes.fromhex(oid))
        return git_object("tree", b"".join(records))

    return digest(entries)


def clean_state(source, manifest):
    observed = guard.clean_state(source)
    require(observed["tree"] == manifest["base_tree"], "BASE_TREE_MISMATCH")
    require(not git(source, "ls-files", "--others", "--exclude-standard"), "UNTRACKED_SOURCE_PRESENT")
    for name, hashes in manifest["files"].items():
        require(not (source / name).is_symlink(), "SOURCE_FILE_SYMLINK")
        require(base.file_hash(source / name) == hashes["before_sha256"], "BASE_FILE_MISMATCH")
    require(source_tree(source, ()) == observed["tree"], "TREE_ALGORITHM_MISMATCH")
    return observed


def patched_state(source, manifest, changed_files, patch, modes):
    require(git(source, "rev-parse", "HEAD").decode().strip() == base.REVISION, "PATCH_HEAD_CHANGED")
    require(git(source, "symbolic-ref", "--short", "HEAD").strip() == b"main", "PATCH_BRANCH_CHANGED")
    require(not git(source, "diff", "--cached", "--binary", "HEAD", "--"), "PATCH_INDEX_CHANGED")
    require(not git(source, "ls-files", "--others", "--exclude-standard"), "UNTRACKED_SOURCE_PRESENT")
    hashes = {}
    for name, expected in manifest["files"].items():
        target = source / name
        require(not target.is_symlink(), "PATCH_FILE_SYMLINK")
        hashes[name] = base.file_hash(target)
        require(hashes[name] == expected["after_sha256" if name in changed_files else "before_sha256"],
                "PATCH_FILE_CHANGED")
        require(stat.S_IMODE(target.stat().st_mode) == modes[name], "PATCH_MODE_CHANGED")
    diff = git(source, "diff", "--no-ext-diff", "--no-textconv", "--binary", "--full-index",
               "--diff-algorithm=myers", "--no-indent-heuristic", "--unified=3",
               "--src-prefix=a/", "--dst-prefix=b/", "HEAD", "--")
    normalized = "".join(line for line in diff.decode().splitlines(keepends=True)
                         if not line.startswith("index "))
    normalized = re.sub(r"^(@@ [-+0-9, ]+ @@).*$", r"\1", normalized, flags=re.MULTILINE)
    require(normalized.encode() == patch, "PATCH_DIFF_CHANGED")
    tree = source_tree(source, changed_files)
    if set(changed_files) == set(manifest["files"]):
        require(tree == manifest["proposed_tree"], "PROPOSED_TREE_MISMATCH")
    return {"head": base.REVISION, "head_tree": manifest["base_tree"], "working_tree": tree,
            "branch": "main", "index_clean": True, "tracked_clean": False,
            "files_sha256": hashes, "full_diff_sha256": base.sha(diff),
            "exact_owned_diff": True}


def observation(label, argv, args, env, replacements, phase, timeout=600, cargo_json=False):
    code, out, err = command(argv, args.source_checkout, env, timeout=timeout)
    row = {"label": label, "argv": [base.normalize(str(a), replacements) for a in argv],
           "exit_code": code, "stderr": base.captured(err, replacements)}
    messages = []
    if cargo_json:
        messages = [json.loads(line) for line in out.splitlines() if line.strip()]
        row["stdout"] = {"raw_bytes": len(out), "raw_sha256": base.sha(out),
                         "retained": "selected executable artifacts and compiler diagnostics"}
        row["compiler_errors"] = [base.normalize(m["message"].get("rendered") or m["message"]["message"], replacements)
                                  for m in messages if m.get("reason") == "compiler-message"
                                  and m.get("message", {}).get("level") == "error"]
    else:
        row["stdout"] = base.captured(out, replacements)
    phase.setdefault("commands", []).append(row)
    return code, out, err, messages


def build(args, env, replacements, phase):
    code, *_ = observation("clean-cli-package", [args.cargo, "clean", "-p", "arcana-agent"],
                            args, env, replacements, phase)
    require(code == 0, "CLI_CLEAN_FAILED")
    argv = [args.cargo, "test", "--locked", "--offline", "-p", "arcana-agent"]
    for name in SUITES:
        argv.extend(("--test", name))
    argv.extend(("--no-run", "--message-format=json"))
    code, _out, _err, messages = observation("build-native-tests", argv, args, env, replacements, phase, cargo_json=True)
    require(code == 0, "NATIVE_BUILD_FAILED")
    require(any(m.get("reason") == "build-finished" and m.get("success") for m in messages), "BUILD_NOT_FINISHED")
    executables = {}
    for name in ("arcana", *SUITES):
        artifacts = [m for m in messages if m.get("reason") == "compiler-artifact"
                     and m.get("executable") and m["target"]["name"] == name]
        require(len(artifacts) == 1, "EXECUTABLE_ARTIFACT_AMBIGUOUS")
        artifact = artifacts[0]
        executable = Path(artifact["executable"]).resolve()
        require(executable.is_relative_to(args.build_dir), "EXECUTABLE_OUTSIDE_BUILD")
        require(Path(artifact["manifest_path"]).resolve() == args.source_checkout / "crates/cli/Cargo.toml",
                "EXECUTABLE_SOURCE_MISMATCH")
        executables[name] = executable
        phase.setdefault("executables", {})[name] = {
            "sha256": base.file_hash(executable), "bytes": executable.stat().st_size,
            "package_id": base.normalize(artifact["package_id"], replacements),
            "target": artifact["target"]["name"], "kind": artifact["target"]["kind"],
            "features": artifact["features"], "profile": artifact["profile"],
        }
    code, out, _err, _messages = observation("cli-version", [executables["arcana"], "version"],
                                            args, env, replacements, phase)
    require(code == 0 and f"({base.REVISION[:7]}-dirty)" in out.decode() and b"WARNING" in out,
            "CLI_BUILD_STAMP_MISMATCH")
    phase["build_stamp_limit"] = "baseline HEAD plus dirty source; the working_tree field identifies this exact proposed tree"
    return executables


def test_counts(raw):
    matches = re.findall(rb"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out", raw)
    require(len(matches) == 1, "TEST_RESULT_MISSING_OR_AMBIGUOUS")
    return tuple(map(int, matches[0]))


def native_cases(args, env, replacements, phase, executables, manifest, red):
    test_env = dict(env, CARGO_BIN_EXE_arcana=str(executables["arcana"]))
    phase["native_test_cli_selection"] = "CARGO_BIN_EXE_arcana set to the recorded Cargo executable artifact"
    phase["native_tests"] = []
    suites = ("run_work_item",) if red else SUITES
    for suite in suites:
        argv = [executables[suite]]
        if red:
            argv.extend((manifest["regression_name"], "--exact"))
        code, out, err, _messages = observation("native-" + suite, argv, args, test_env, replacements, phase)
        counts = test_counts(out)
        phase["native_tests"].append({"suite": suite, "passed": counts[0], "failed": counts[1],
                                      "ignored": counts[2], "measured": counts[3], "filtered_out": counts[4]})
        if red:
            require(code != 0 and counts == (0, 1, 0, 0, 6), "BASELINE_DID_NOT_FAIL_NEW_REGRESSION")
            require(b"arcana run: CONTRACT_AUTHORITY_UNAVAILABLE:" in out + err,
                    "BASELINE_FAILURE_NOT_AUTHORITY_CONTINUATION")
            phase["expected_failure_observed"] = True
        else:
            require(code == 0 and counts == EXPECTED_GREEN[suite], "FIXED_NATIVE_TEST_MISMATCH")
    for name, executable in executables.items():
        require(base.file_hash(executable) == phase["executables"][name]["sha256"], "EXECUTABLE_CHANGED")
    phase["executables_unchanged_during_tests"] = True


def phase_run(args, manifest, patch, files, modes, env, replacements, record, red):
    phase = {"id": "regression-on-baseline" if red else "full-adoption-patch", "red_control": red}
    record["phases"].append(phase)
    mutation_attempted = False
    with tempfile.TemporaryDirectory(prefix="identity-adoption-patch-") as temporary:
        frozen = Path(temporary) / "owned.patch"
        frozen.write_bytes(patch)
        frozen.chmod(0o400)
        try:
            git(args.source_checkout, "apply", "--check", "--whitespace=error-all", str(frozen))
            mutation_attempted = True
            git(args.source_checkout, "apply", "--whitespace=error-all", str(frozen))
            phase["source_before_build"] = patched_state(args.source_checkout, manifest, files, patch, modes)
            executables = build(args, env, replacements, phase)
            require(patched_state(args.source_checkout, manifest, files, patch, modes) == phase["source_before_build"],
                    "SOURCE_CHANGED_DURING_BUILD")
            native_cases(args, env, replacements, phase, executables, manifest, red)
            if not red:
                require(patched_state(args.source_checkout, manifest, files, patch, modes) == phase["source_before_build"],
                        "SOURCE_CHANGED_BEFORE_EXPORT")
                # Keep the exact tested file bodies outside the public evidence
                # repository for a later, separately authorized upstream draft.
                args.export_dir.mkdir()
                exported = {}
                for name, hashes in manifest["files"].items():
                    raw = (args.source_checkout / name).read_bytes()
                    require(base.sha(raw) == hashes["after_sha256"], "EXPORT_SOURCE_MISMATCH")
                    target = args.export_dir / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                    target.chmod(modes[name])
                    require(base.file_hash(target) == hashes["after_sha256"], "EXPORT_WRITE_MISMATCH")
                    exported[name] = {"sha256": hashes["after_sha256"], "git_blob": hashes["after_blob"]}
                phase["export"] = {"scope": "exact tested three files, retained outside this public repository",
                                   "files": exported, "complete_source_tree": manifest["proposed_tree"]}
                for label, argv in (
                    ("format-check", [args.cargo, "fmt", "--all", "--", "--check"]),
                    ("targeted-clippy", [args.cargo, "clippy", "--locked", "--offline", "-p", "arcana-agent",
                                        "--test", SUITES[0], "--test", SUITES[1], "--", "-D", "warnings"]),
                ):
                    code, *_ = observation(label, argv, args, env, replacements, phase)
                    require(code == 0, "FORMAT_OR_TARGETED_CLIPPY_FAILED")
            phase["source_after_checks"] = patched_state(args.source_checkout, manifest, files, patch, modes)
            require(phase["source_before_build"] == phase["source_after_checks"], "SOURCE_CHANGED_DURING_CHECKS")
            phase["checks_passed"] = True
        finally:
            if mutation_attempted:
                try:
                    require(guard.CHILDREN_QUIESCENT, "CHILD_CLEANUP_UNCONFIRMED")
                    patched_state(args.source_checkout, manifest, files, patch, modes)
                    git(args.source_checkout, "apply", "--reverse", "--check", str(frozen))
                    git(args.source_checkout, "apply", "--reverse", str(frozen))
                    restored = clean_state(args.source_checkout, manifest)
                    require(restored == record["source_before"], "SOURCE_RESTORATION_MISMATCH")
                    phase["source_after_restore"] = restored
                    phase["restoration"] = "restored_exact_baseline"
                except BaseException:
                    phase["restoration"] = "refused_or_failed; preserve source for inspection; no broad reset"
                    raise


def run(args, record):
    require(os.name == "posix", "PROCESS_GROUP_PLATFORM_UNSUPPORTED")
    require(not any(name in os.environ for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                                   "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES")),
            "AMBIENT_GIT_CONTEXT_UNSUPPORTED")
    raw_manifest, raw_patch = MANIFEST.read_bytes(), PATCH.read_bytes()
    require(base.sha(raw_manifest) == MANIFEST_HASH and base.sha(raw_patch) == PATCH_HASH, "RETAINED_INPUT_CHANGED")
    manifest = json.loads(raw_manifest)
    require(manifest["base_revision"] == base.REVISION, "SOURCE_PIN_MISMATCH")
    require(not args.export_dir.exists() and args.export_dir.parent.is_dir(), "EXPORT_DIRECTORY_INVALID")
    record["source_before"] = clean_state(args.source_checkout, manifest)
    owned_inputs = [Path(__file__), MANIFEST, PATCH, ROOT.parent / "run_guard.py", ROOT.parent / "run.py"]
    input_hashes = {str(p.relative_to(ROOT.parent)): base.file_hash(p) for p in owned_inputs}
    record["inputs_sha256"] = input_hashes
    record["patch"] = {"sha256": PATCH_HASH, "utf8": raw_patch.decode(), "manifest": manifest}
    modes = {name: stat.S_IMODE((args.source_checkout / name).stat().st_mode) for name in manifest["files"]}
    chunks = [b"diff --git " + chunk for chunk in raw_patch.split(b"diff --git ")[1:]]
    test_chunks = [chunk for chunk in chunks if chunk.startswith(f"diff --git a/{TEST_FILE} b/{TEST_FILE}\n".encode())]
    require(len(test_chunks) == 1 and len(chunks) == 3, "PATCH_PATHS_MISMATCH")
    args.build_dir.mkdir(parents=True, exist_ok=True)
    record["phases"] = []
    with tempfile.TemporaryDirectory(prefix="identity-adoption-env-") as temporary:
        temporary = Path(temporary).resolve()
        env = {"PATH": str(args.cargo.parent) + os.pathsep + "/usr/bin:/bin", "LANG": "C.UTF-8",
               "RUSTC": str(args.rustc), "RUSTFMT": str(args.cargo.parent / "rustfmt"),
               "CARGO_TARGET_DIR": str(args.build_dir), "CARGO_TERM_COLOR": "never",
               "CARGO_HOME": str(Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo")).resolve())}
        for kind in ("CONFIG", "DATA", "CACHE", "STATE"):
            location = temporary / kind.lower()
            location.mkdir()
            env["XDG_" + kind + "_HOME"] = str(location)
        replacements = {str(args.source_checkout): "<SOURCE_CHECKOUT>", str(args.build_dir): "<BUILD_DIR>",
                        str(args.cargo): "<CARGO>", str(args.rustc): "<RUSTC>",
                        str(args.cargo.parent): "<TOOLCHAIN_BIN>", env["CARGO_HOME"]: "<CARGO_HOME>",
                        str(ARCHITECTURE): "<ARCHITECTURE_CHECKOUT>", str(temporary): "<ISOLATED_XDG>",
                        str(ARCHITECTURE.parent): "<WORKSPACE>"}
        record["environment"] = {
            "strategy": "allowlisted toolchain/PATH/LANG/Cargo cache plus isolated XDG directories",
            "inherited_arcana_variables": False, "model_token_present": False, "proxy_variables_present": False,
            "production_endpoint_override": False, "cargo_network": "--offline --locked",
            "compiler_overrides": "explicit pinned rustc; no inherited wrappers, bootstrap or build-stamp overrides",
            "native_test_endpoints": "Wiremock loopback URLs and synthetic key files from retained upstream tests",
        }
        for label, argv in (
            ("rustc-version", [args.rustc, "--version", "--verbose"]),
            ("cargo-version", [args.cargo, "--version", "--verbose"]),
            ("rustfmt-version", [args.cargo.parent / "rustfmt", "--version"]),
            ("clippy-version", [args.cargo.parent / "cargo-clippy", "--version"]),
        ):
            code, *_ = observation(label, argv, args, env, replacements, record, timeout=60)
            require(code == 0, "TOOLCHAIN_COMMAND_FAILED")
        phase_run(args, manifest, test_chunks[0], (TEST_FILE,), modes, env, replacements, record, True)
        phase_run(args, manifest, raw_patch, tuple(manifest["files"]), modes, env, replacements, record, False)
    require(all(base.file_hash(p) == input_hashes[str(p.relative_to(ROOT.parent))] for p in owned_inputs),
            "HARNESS_INPUT_CHANGED")
    record["source_after"] = clean_state(args.source_checkout, manifest)
    require(record["source_before"] == record["source_after"], "FINAL_SOURCE_MISMATCH")
    record["inputs_unchanged"] = True
    record["summary"] = {"new_regression_fails_before_guard": True, "fixed_native_passed": 18,
                         "fixed_native_ignored": 1, "fixed_native_failed": 0, "format_check_passed": True,
                         "targeted_clippy_passed": True, "proposed_tree": manifest["proposed_tree"],
                         "source_restored": True, "accepted_tasks": 0, "upstream_release": False}
    record["status"] = "passed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-checkout", "cargo", "rustc", "build-dir", "export-dir", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    for name, value in vars(args).items():
        setattr(args, name, value.resolve())
    invalid = (args.report.parent != ROOT or not re.fullmatch(r"results(?:-[a-z0-9.]+)+\.json", args.report.name)
               or args.report in (args.cargo, args.rustc) or args.report.is_relative_to(args.source_checkout)
               or args.build_dir.is_relative_to(args.source_checkout) or args.build_dir.is_relative_to(ARCHITECTURE)
               or args.source_checkout.is_relative_to(args.build_dir) or ARCHITECTURE.is_relative_to(args.build_dir)
               or any(args.export_dir.is_relative_to(root) or root.is_relative_to(args.export_dir)
                      for root in (args.source_checkout, ARCHITECTURE, args.build_dir))
               or args.export_dir in (args.cargo, args.rustc))
    if invalid:
        print(json.dumps({"status": "failed", "code": "OUTPUT_PATH_INVALID"}))
        return 2
    record = {"version": 1, "status": "failed", "source_revision": base.REVISION,
              "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "native upstream regression on exact test-only and full adoption trees",
              "remote_upstream_mutation": False, "authority_grant_supplied": False,
              "model_network_call_count": None,
              "model_observation_limit": "missing-token continuation sentinel and source control flow; no endpoint request counter",
              "command_supervision": "POSIX process-group cleanup on BaseException before guarded source restoration"}
    def terminate(_signum, _frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, terminate)
    try:
        run(args, record)
    except base.Refusal as error:
        record["failure"] = str(error)
    except KeyboardInterrupt:
        record["failure"] = "INTERRUPTED"
    except Exception as error:
        record["failure"] = "HARNESS_ERROR:" + type(error).__name__
    record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    args.report.write_text(json.dumps(record, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n")
    print(json.dumps({"status": record["status"], "failure": record.get("failure"), "summary": record.get("summary"),
                      "restoration": [p.get("restoration") for p in record.get("phases", [])]}))
    return 0 if record["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
