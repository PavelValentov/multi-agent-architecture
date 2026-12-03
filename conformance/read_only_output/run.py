#!/usr/bin/env python3
"""Measure the frozen read-only output proposal, then reverse only owned edits.

The caller must hold the exclusive source/build-cache lease. No real model or
authority is selected: retained tests use a scripted connector and loopback mocks.
Process-group cleanup covers these reviewed test processes, not arbitrary code
that deliberately escapes its group with setsid; this runner is not a sandbox.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parent
ARCHITECTURE = ROOT.parent.parent
REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
BASE_TREE = "73fb41af7e5ae6da1094fd854550e06741a4c799"
TEST_FILE = "crates/cli/tests/read_only_output.rs"
SUITES = ("read_only_output", "run_effect", "run_work_item", "run_work_item_readiness",
          "docs_truth", "prose_claims", "printed_output")
REGRESSIONS = {
    "regression_read_only_driver_prompt_requests_the_assessment_itself": "R14C_READ_ONLY_PROMPT_MISSING",
    "regression_evidence_option_is_available_only_with_a_work_item": "R14C_EVIDENCE_OPTION_MISSING",
}
MAX_OUTPUT = 32 * 1024 * 1024
CHILDREN_QUIESCENT = True


class Refusal(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Refusal(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_hash(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def captured(raw):
    result = {"raw_bytes": len(raw), "raw_sha256": sha(raw)}
    try:
        result["utf8"] = raw.decode("utf-8")
    except UnicodeDecodeError:
        result["base64"] = base64.b64encode(raw).decode("ascii")
    return result


def stop_process_group(process):
    """Reap the direct child and prove its original process group disappeared."""
    deadline = time.monotonic() + 10
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait(timeout=max(0, deadline - time.monotonic()))
    while True:
        try:
            os.killpg(process.pid, 0)
        except ProcessLookupError:
            return
        require(time.monotonic() < deadline, "PROCESS_GROUP_CLEANUP_UNCONFIRMED")
        time.sleep(0.05)


def observation(label, argv, cwd, env, record, timeout=600):
    """Retain stdout/stderr even on timeout, interruption, or a failed child."""
    global CHILDREN_QUIESCENT
    row = {"label": label, "argv": list(map(str, argv)), "cwd": str(cwd)}
    record.setdefault("commands", []).append(row)
    process = None
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        try:
            process = subprocess.Popen(
                row["argv"], cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                stdout=stdout, stderr=stderr, start_new_session=True,
            )
            CHILDREN_QUIESCENT = False
            deadline = time.monotonic() + timeout
            while process.poll() is None:
                require(time.monotonic() < deadline, "COMMAND_TIMEOUT: " + label)
                require(max(os.fstat(stdout.fileno()).st_size, os.fstat(stderr.fileno()).st_size)
                        <= MAX_OUTPUT, "COMMAND_OUTPUT_LIMIT: " + label)
                try:
                    process.wait(timeout=0.1)
                except subprocess.TimeoutExpired:
                    pass
        except BaseException as error:
            row["failure"] = str(error) or type(error).__name__
            raise
        finally:
            try:
                if process is not None:
                    # Reaping only the direct child would not stop a surviving
                    # descendant from writing while source is being restored.
                    CHILDREN_QUIESCENT = False
                    stop_process_group(process)
                    CHILDREN_QUIESCENT = True
            except BaseException as error:
                row["cleanup_failure"] = str(error) or type(error).__name__
                raise
            finally:
                if process is not None:
                    row["exit_code"] = process.returncode
                stdout.seek(0)
                stderr.seek(0)
                out, err = stdout.read(), stderr.read()
                row["stdout"], row["stderr"] = captured(out), captured(err)
    require(max(len(out), len(err)) <= MAX_OUTPUT, "COMMAND_OUTPUT_LIMIT: " + label)
    return row["exit_code"], out, err


def git(source, record, *arguments):
    env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "GIT_OPTIONAL_LOCKS": "0",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_TERMINAL_PROMPT": "0"}
    code, out, _ = observation("git-" + arguments[0],
                               ["git", "-c", "core.fsmonitor=false", *arguments],
                               source, env, record, timeout=60)
    require(code == 0, "SOURCE_GIT_COMMAND_FAILED: " + arguments[0])
    return out


def git_object(kind, raw):
    return hashlib.sha1(kind.encode() + b" " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def tree_digest(entries):
    """Hash complete Git trees in memory, including newly added file paths."""
    root = {}
    for path, value in entries.items():
        node = root
        parts = path.split("/")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
            require(isinstance(node, dict), "TREE_PATH_COLLISION")
        require(parts[-1] not in node, "TREE_PATH_COLLISION")
        node[parts[-1]] = value

    def digest(node):
        rows = []
        for name, value in sorted(node.items(), key=lambda pair: (
                pair[0] + ("/" if isinstance(pair[1], dict) else "")).encode()):
            mode, oid = ("40000", digest(value)) if isinstance(value, dict) else value
            rows.append(mode.encode() + b" " + name.encode() + b"\0" + bytes.fromhex(oid))
        return git_object("tree", b"".join(rows))

    return digest(root)


def safe_file(source, name):
    path = PurePosixPath(name)
    require(name == str(path) and not path.is_absolute() and name and
            all(part not in (".", "..", ".git") for part in path.parts), "UNSAFE_SOURCE_PATH")
    target = source
    for part in path.parts:
        target = target / part
        require(not target.is_symlink(), "SOURCE_PATH_SYMLINK: " + name)
    return target


def head_entries(source, record):
    entries = {}
    for row in git(source, record, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
        if not row:
            continue
        metadata, path = row.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        require(kind == "blob" and mode in ("100644", "100755"), "UNSUPPORTED_SOURCE_ENTRY")
        name = path.decode("utf-8")
        safe_file(source, name)
        entries[name] = (mode, oid)
    require(tree_digest(entries) == BASE_TREE, "TREE_ALGORITHM_OR_BASE_TREE_MISMATCH")
    return entries


def source_state(args, manifest, entries, selected, baseline_index, modes, record):
    source = args.source_checkout
    require(git(source, record, "rev-parse", "HEAD").decode().strip() == REVISION, "SOURCE_HEAD_CHANGED")
    require(git(source, record, "rev-parse", "HEAD^{tree}").decode().strip() == BASE_TREE,
            "SOURCE_HEAD_TREE_CHANGED")
    require(git(source, record, "symbolic-ref", "--short", "HEAD").strip() == b"main", "SOURCE_BRANCH_CHANGED")
    require(not git(source, record, "diff", "--cached", "--no-ext-diff", "--no-textconv", "HEAD", "--"),
            "SOURCE_INDEX_DIRTY")
    index_hash = file_hash(source / ".git/index")
    require(index_hash == baseline_index, "SOURCE_INDEX_BYTES_CHANGED")
    actual_untracked = {row.decode() for row in git(source, record, "ls-files", "--others", "-z").split(b"\0") if row}
    added = {name for name in selected if manifest["files"][name]["before_blob"] is None}
    require(actual_untracked == added, "UNEXPECTED_UNTRACKED_SOURCE: " + repr(sorted(actual_untracked ^ added)))
    actual = {}
    changed = []
    for name, expected in entries.items():
        target = safe_file(source, name)
        require(target.is_file(), "SOURCE_FILE_MISSING: " + name)
        mode = "100755" if target.stat().st_mode & stat.S_IXUSR else "100644"
        observed = (mode, git_object("blob", target.read_bytes()))
        actual[name] = observed
        if observed != expected:
            changed.append(name)
    require(set(changed) == set(selected) - added, "UNEXPECTED_TRACKED_SOURCE_CHANGES")
    owned = {}
    for name, hashes in manifest["files"].items():
        target = safe_file(source, name)
        if name not in selected and hashes["before_blob"] is None:
            require(not target.exists(), "UNEXPECTED_ADDED_SOURCE: " + name)
            continue
        raw = target.read_bytes()
        prefix = "after" if name in selected else "before"
        require(sha(raw) == hashes[prefix + "_sha256"] and git_object("blob", raw) == hashes[prefix + "_blob"],
                "OWNED_SOURCE_BYTES_CHANGED: " + name)
        require(stat.S_IMODE(target.stat().st_mode) == modes[name], "OWNED_SOURCE_MODE_CHANGED: " + name)
        if name in added:
            actual[name] = (hashes["mode"], git_object("blob", raw))
        owned[name] = {"sha256": sha(raw), "git_blob": git_object("blob", raw)}
    expected_tree = (manifest["proposed_tree"] if set(selected) == set(manifest["files"]) else
                     manifest["baseline_test_tree"] if selected else BASE_TREE)
    observed_tree = tree_digest(actual)
    require(observed_tree == expected_tree, "WORKING_SOURCE_TREE_MISMATCH")
    return {"head": REVISION, "head_tree": BASE_TREE, "working_tree": observed_tree,
            "branch": "main", "index_clean": True, "index_sha256": index_hash,
            "tracked_clean": not changed, "added_files": sorted(added), "changed_files": sorted(changed),
            "source_equals_head": not changed and not added, "owned_files": owned,
            "tree_scope": "all actual tracked file bytes and modes plus exact owned new files; no index/object writes"}


def load_inputs(args, record):
    raw_manifest, raw_patch = args.manifest.read_bytes(), args.patch.read_bytes()
    require(sha(raw_manifest) == args.manifest_sha256, "MANIFEST_HASH_MISMATCH")
    manifest = json.loads(raw_manifest)
    require(manifest.get("version") == 1, "MANIFEST_VERSION_UNSUPPORTED")
    require(manifest["base_revision"] == REVISION and manifest["base_tree"] == BASE_TREE, "BASE_PIN_MISMATCH")
    require(sha(raw_patch) == manifest["patch_sha256"], "PATCH_HASH_MISMATCH")
    require(manifest["private_test_filter"] == "work_item::", "PRIVATE_FILTER_MISMATCH")
    require({item["name"]: item["failure_marker"] for item in manifest["regressions"]} == REGRESSIONS and
            len(manifest["regressions"]) == len(REGRESSIONS), "REGRESSION_CONTROLS_MISMATCH")
    for field in ("proposed_tree", "baseline_test_tree"):
        require(re.fullmatch(r"[0-9a-f]{40}", manifest[field]), "INVALID_TREE_PIN")
    require(TEST_FILE in manifest["files"] and len(manifest["files"]) > 1, "MANIFEST_FILES_MISSING")
    for name, hashes in manifest["files"].items():
        safe_file(args.source_checkout, name)
        require(hashes["mode"] in ("100644", "100755"), "UNSUPPORTED_PATCH_MODE")
        for prefix in ("before", "after"):
            blob, digest = hashes[prefix + "_blob"], hashes[prefix + "_sha256"]
            if prefix == "before" and blob is None:
                require(digest is None, "INCONSISTENT_NEW_FILE_HASH")
            else:
                require(isinstance(blob, str) and re.fullmatch(r"[0-9a-f]{40}", blob) and
                        isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest), "INVALID_FILE_HASH")
        require(hashes["before_blob"] != hashes["after_blob"], "UNCHANGED_MANIFEST_FILE")
    require(manifest["files"][TEST_FILE]["before_blob"] is None, "BASELINE_CONTROL_MUST_BE_NEW_TEST_FILE")
    chunks = {}
    require(raw_patch.startswith(b"diff --git "), "PATCH_HEADER_MISSING")
    for chunk in raw_patch.split(b"diff --git ")[1:]:
        header = chunk.splitlines()[0].decode()
        match = re.fullmatch(r"a/(\S+) b/(\S+)", header)
        require(match and match[1] == match[2] and match[1] not in chunks, "PATCH_PATHS_INVALID")
        chunks[match[1]] = b"diff --git " + chunk
    require(set(chunks) == set(manifest["files"]), "PATCH_PATHS_MISMATCH")
    record["inputs"] = {"manifest_sha256": sha(raw_manifest), "manifest": manifest,
                        "patch": captured(raw_patch), "runner_sha256": file_hash(Path(__file__))}
    return manifest, raw_patch, chunks[TEST_FILE]


def build(args, env, phase, red):
    # Refresh the package's build stamp when switching baseline/candidate trees.
    code, _, _ = observation("clean-cli-package", [args.cargo, "clean", "-p", "arcana-agent"],
                             args.source_checkout, env, phase)
    require(code == 0, "CLI_CLEAN_FAILED")
    suites = ("read_only_output",) if red else SUITES
    argv = [args.cargo, "test", "--locked", "--offline", "-p", "arcana-agent"]
    if not red:
        argv.append("--lib")
    for name in suites:
        argv.extend(("--test", name))
    argv.extend(("--no-run", "--message-format=json"))
    code, out, _ = observation("build-native-tests", argv, args.source_checkout, env, phase)
    require(code == 0, "NATIVE_BUILD_FAILED")
    messages = [json.loads(line) for line in out.splitlines() if line.strip()]
    require(any(m.get("reason") == "build-finished" and m.get("success") for m in messages), "BUILD_NOT_FINISHED")
    executables = {}
    for name in ("arcana", *suites, *(() if red else ("arcana_cli",))):
        artifacts = [m for m in messages if m.get("reason") == "compiler-artifact"
                     and m.get("executable") and m["target"]["name"] == name
                     and (not m["profile"]["test"] if name == "arcana" else m["profile"]["test"])]
        require(len(artifacts) == 1, "EXECUTABLE_ARTIFACT_AMBIGUOUS: " + name)
        artifact = artifacts[0]
        executable = Path(artifact["executable"]).resolve()
        require(executable.is_relative_to(args.build_dir) and executable.is_file(), "EXECUTABLE_OUTSIDE_BUILD")
        require(Path(artifact["manifest_path"]).resolve() == args.source_checkout / "crates/cli/Cargo.toml",
                "EXECUTABLE_SOURCE_MISMATCH")
        executables[name] = executable
        phase.setdefault("executables", {})[name] = {
            "path": str(executable), "sha256": file_hash(executable), "bytes": executable.stat().st_size,
            "package_id": artifact["package_id"], "target": name, "kind": artifact["target"]["kind"],
            "features": artifact["features"], "profile": artifact["profile"],
        }
    code, out, _ = observation("cli-version", [executables["arcana"], "version"], args.source_checkout, env, phase)
    expected_stamp = REVISION[:7] + ("" if red else "-dirty")
    require(code == 0 and f"({expected_stamp})".encode() in out and
            ((b"WARNING" not in out) if red else (b"WARNING" in out)), "CLI_BUILD_STAMP_MISMATCH")
    phase["build_stamp_limit"] = (
        "baseline build.rs excludes untracked files: its clean HEAD stamp omits the added regression test; "
        "working_tree records that exact added source" if red else
        "HEAD plus dirty source; working_tree separately identifies the complete measured candidate")
    return executables


def test_counts(raw):
    matches = re.findall(rb"test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out", raw)
    require(len(matches) == 1, "TEST_RESULT_MISSING_OR_AMBIGUOUS")
    return dict(zip(("passed", "failed", "ignored", "measured", "filtered_out"), map(int, matches[0])))


def native_tests(args, env, phase, executables, manifest, red):
    env = dict(env, CARGO_BIN_EXE_arcana=str(executables["arcana"]))
    phase["native_test_cli_selection"] = "recorded Cargo arcana executable through CARGO_BIN_EXE_arcana"
    phase["native_tests"] = []
    failures = []
    selections = [("read_only_output", name, True) for name in REGRESSIONS] if red else [
        *((name, None, False) for name in SUITES), ("arcana_cli", manifest["private_test_filter"], False)]
    for suite, filter_, exact in selections:
        executable = executables[suite]
        require(file_hash(executable) == phase["executables"][suite]["sha256"], "EXECUTABLE_CHANGED")
        selected = [executable] + ([filter_] if filter_ else []) + (["--exact"] if exact else [])
        code, listed, _ = observation("list-" + suite + ("-" + filter_ if filter_ else ""),
                                      [*selected, "--list", "--format", "terse"], args.source_checkout, env, phase)
        names = [line[:-6] for line in listed.decode().splitlines() if line.endswith(": test")]
        require(code == 0 and names and len(names) == len(set(names)), "NATIVE_TEST_LIST_INVALID")
        code, out, err = observation("native-" + suite + ("-" + filter_ if filter_ else ""),
                                     [*selected, "--nocapture", "--test-threads=1"], args.source_checkout, env, phase)
        row = {"suite": suite, "filter": filter_, "exact": exact, "test_names": names, "exit_code": code}
        phase["native_tests"].append(row)
        try:
            counts = test_counts(out)
            row.update(counts)
            require(counts["passed"] + counts["failed"] + counts["ignored"] == len(names) and
                    counts["measured"] == 0, "NATIVE_TEST_COUNTS_DISAGREE_WITH_LIST")
            if red:
                require(names == [filter_] and code != 0 and counts["failed"] == 1 and
                        counts["passed"] == counts["ignored"] == 0, "BASELINE_DID_NOT_FAIL_REGRESSION")
                require(REGRESSIONS[filter_].encode() in out + err, "BASELINE_FAILURE_MARKER_MISSING")
                row["expected_assertion_failure_observed"] = True
            else:
                require(code == 0 and counts["failed"] == 0 and counts["passed"] > 0, "CANDIDATE_NATIVE_TEST_FAILED")
            observations = []
            for line in (out + b"\n" + err).decode().splitlines():
                if "CAPTURE_OBSERVATION " in line:
                    observations.append(json.loads(line.split("CAPTURE_OBSERVATION ", 1)[1]))
            if observations:
                row["capture_observations"] = observations
            if suite == "arcana_cli":
                require(observations, "NATIVE_CAPTURE_OBSERVATIONS_MISSING")
            row["check_passed"] = True
        except (Refusal, ValueError) as error:
            row["check_passed"] = False
            row["failure"] = str(error)
            failures.append(str(error))
    for name, executable in executables.items():
        require(file_hash(executable) == phase["executables"][name]["sha256"], "EXECUTABLE_CHANGED: " + name)
    phase["executables_unchanged_during_tests"] = True
    return failures


def phase_run(args, manifest, entries, baseline_index, modes, patch, selected, env, record, red):
    phase = {"id": "regressions-on-baseline" if red else "full-output-proposal", "red_control": red}
    record.setdefault("phases", []).append(phase)
    mutation_attempted = False
    with tempfile.TemporaryDirectory(prefix="read-only-output-patch-") as temporary:
        frozen = Path(temporary) / "owned.patch"
        frozen.write_bytes(patch)
        frozen.chmod(0o400)
        try:
            source_state(args, manifest, entries, (), baseline_index, modes, phase)
            git(args.source_checkout, phase, "apply", "--check", "--whitespace=error-all", str(frozen))
            mutation_attempted = True
            git(args.source_checkout, phase, "apply", "--whitespace=error-all", str(frozen))
            before = source_state(args, manifest, entries, selected, baseline_index, modes, phase)
            phase["source_before_build"] = before
            executables = build(args, env, phase, red)
            require(source_state(args, manifest, entries, selected, baseline_index, modes, phase) == before,
                    "SOURCE_CHANGED_DURING_BUILD")
            failures = native_tests(args, env, phase, executables, manifest, red)
            if not red:
                code, _, _ = observation("format-check", [args.cargo, "fmt", "--all", "--", "--check"],
                                         args.source_checkout, env, phase)
                if code != 0:
                    failures.append("FORMAT_CHECK_FAILED")
            phase["source_after_checks"] = source_state(args, manifest, entries, selected, baseline_index, modes, phase)
            require(phase["source_after_checks"] == before, "SOURCE_CHANGED_DURING_CHECKS")
            require(not failures, "; ".join(failures))
            phase["checks_passed"] = True
        except BaseException as error:
            phase["failure"] = str(error) or type(error).__name__
            raise
        finally:
            if mutation_attempted:
                try:
                    require(CHILDREN_QUIESCENT, "CHILD_CLEANUP_UNCONFIRMED")
                    source_state(args, manifest, entries, selected, baseline_index, modes, phase)
                    require(frozen.read_bytes() == patch, "FROZEN_PATCH_CHANGED")
                    git(args.source_checkout, phase, "apply", "--reverse", "--check", str(frozen))
                    git(args.source_checkout, phase, "apply", "--reverse", str(frozen))
                    restored = source_state(args, manifest, entries, (), baseline_index, modes, phase)
                    require(restored == record["source_before"], "SOURCE_RESTORATION_MISMATCH")
                    phase["source_after_restore"] = restored
                    phase["restoration"] = "restored exact baseline; only owned modified and added files reversed"
                except BaseException as error:
                    phase["restoration"] = "refused or failed; preserved source for inspection; no broad reset"
                    phase["restoration_failure"] = str(error) or type(error).__name__
                    raise


def run(args, record):
    require(os.name == "posix", "PROCESS_GROUP_PLATFORM_UNSUPPORTED")
    require(not any(name in os.environ for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                                   "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES")),
            "AMBIENT_GIT_CONTEXT_UNSUPPORTED")
    source = args.source_checkout
    require((source / ".git").is_dir() and not (source / ".git").is_symlink(), "CANONICAL_CHECKOUT_REQUIRED")
    require(Path(git(source, record, "rev-parse", "--show-toplevel").decode().strip()).resolve() == source,
            "SOURCE_ROOT_MISMATCH")
    require(git(source, record, "rev-parse", "--show-object-format").strip() == b"sha1", "GIT_OBJECT_FORMAT_UNSUPPORTED")
    manifest, patch, test_patch = load_inputs(args, record)
    entries = head_entries(source, record)
    modes = {}
    for name, hashes in manifest["files"].items():
        target = safe_file(source, name)
        if hashes["before_blob"] is None:
            require(name not in entries and not target.exists(), "NEW_SOURCE_FILE_ALREADY_EXISTS")
            modes[name] = 0o755 if hashes["mode"] == "100755" else 0o644
        else:
            require(entries.get(name) == (hashes["mode"], hashes["before_blob"]), "MANIFEST_BASE_ENTRY_MISMATCH")
            modes[name] = stat.S_IMODE(target.stat().st_mode)
    index_hash = file_hash(source / ".git/index")
    record["source_before"] = source_state(args, manifest, entries, (), index_hash, modes, record)
    args.build_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="read-only-output-env-") as temporary:
        private = Path(temporary)
        env = {"PATH": str(args.cargo.parent) + os.pathsep + "/usr/bin:/bin", "LANG": "C.UTF-8",
               "RUSTC": str(args.rustc), "RUSTFMT": str(args.cargo.parent / "rustfmt"),
               "CARGO_TARGET_DIR": str(args.build_dir), "CARGO_TERM_COLOR": "never",
               "CARGO_HOME": str(Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo")).resolve()),
               "GIT_OPTIONAL_LOCKS": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
               "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.fsmonitor", "GIT_CONFIG_VALUE_0": "false"}
        for kind in ("CONFIG", "DATA", "CACHE", "STATE"):
            location = private / kind.lower()
            location.mkdir()
            env["XDG_" + kind + "_HOME"] = str(location)
        record["environment"] = {
            "strategy": "allowlisted toolchain/PATH/LANG/Cargo cache and isolated XDG directories",
            "model_credentials_inherited": False, "proxy_variables_inherited": False,
            "compiler_wrappers_or_flags_inherited": False, "cargo_network": "--locked --offline",
            "native_scope": "scripted connector, synthetic key files, loopback mock servers; no real authority/model",
            "cache_lease": "caller must hold exclusive source/cache lease for the whole invocation",
            "process_cleanup": "kill original process group, reap direct child, require group disappearance before restoration",
            "process_scope_limit": "reviewed local tests; descendants that deliberately escape with setsid are outside this bounded harness",
        }
        for label, argv, marker in (
            ("rustc-version", [args.rustc, "--version", "--verbose"], b"rustc 1.89.0"),
            ("cargo-version", [args.cargo, "--version", "--verbose"], b"cargo 1.89.0"),
            ("rustfmt-version", [args.cargo.parent / "rustfmt", "--version"], b"rustfmt"),
        ):
            code, out, _ = observation(label, argv, source, env, record, timeout=60)
            require(code == 0 and marker in out, "TOOLCHAIN_VERSION_MISMATCH")
        phase_run(args, manifest, entries, index_hash, modes, test_patch, (TEST_FILE,), env, record, True)
        phase_run(args, manifest, entries, index_hash, modes, patch, tuple(manifest["files"]), env, record, False)
    record["source_after"] = source_state(args, manifest, entries, (), index_hash, modes, record)
    require(record["source_after"] == record["source_before"], "FINAL_SOURCE_RESTORATION_MISMATCH")
    require(sha(args.manifest.read_bytes()) == record["inputs"]["manifest_sha256"] and
            sha(args.patch.read_bytes()) == manifest["patch_sha256"] and
            file_hash(Path(__file__)) == record["inputs"]["runner_sha256"], "RETAINED_INPUT_CHANGED")
    record["status"] = "passed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-checkout", type=Path, required=True)
    parser.add_argument("--cargo", type=Path, required=True)
    parser.add_argument("--rustc", type=Path)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--output", "--report", dest="output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=ROOT / "manifest.json")
    parser.add_argument("--patch", type=Path, default=ROOT / "upstream-proposal.patch")
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args(argv)
    args.rustc = args.rustc or args.cargo.parent / "rustc"
    for field in ("source_checkout", "cargo", "rustc", "build_dir", "output", "manifest", "patch"):
        setattr(args, field, getattr(args, field).resolve())
    require(args.output.parent == ROOT and re.fullmatch(r"results-[a-zA-Z0-9_.-]+\.json", args.output.name)
            and not args.output.exists(), "OUTPUT_MUST_BE_NEW_RETAINED_REPORT")
    require(args.source_checkout != ARCHITECTURE and not args.source_checkout.is_relative_to(ARCHITECTURE)
            and not ARCHITECTURE.is_relative_to(args.source_checkout), "SOURCE_CHECKOUT_OVERLAPS_ARCHITECTURE")
    require(all(not args.build_dir.is_relative_to(root) and not root.is_relative_to(args.build_dir)
                for root in (args.source_checkout, ARCHITECTURE)), "BUILD_DIRECTORY_OVERLAPS_SOURCE")
    require(re.fullmatch(r"[0-9a-f]{64}", args.manifest_sha256), "MANIFEST_PIN_INVALID")
    record = {"version": 1, "status": "failed", "started_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "finite native regression and output-retention candidate; no real task acceptance or recovery"}

    def interrupted(_signal, _frame):
        raise KeyboardInterrupt("INTERRUPTED")

    signal.signal(signal.SIGTERM, interrupted)
    try:
        run(args, record)
    except (Refusal, KeyboardInterrupt) as error:
        record["failure"] = str(error) or type(error).__name__
    except Exception as error:
        record["failure"] = type(error).__name__ + ": " + str(error)
    finally:
        record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": record["status"], "failure": record.get("failure"), "report": str(args.output)}))
    return 0 if record["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
