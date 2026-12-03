#!/usr/bin/env python3
"""Apply, measure and safely reverse the exact proposed task-identity guard."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parent
PATCH = ROOT / "requested-task-identity.patch"
PATCH_HASH = "d794da82e9a5a2cf584a8b10d6cc6191ddfc09115c11571ea9226a9a0db693c3"
WORK_ITEM = "crates/cli/src/work_item.rs"
BASE_FILE_HASH = "7e06d71b1221f5c939aba1217d5e5040d1624ecc857fcbbbefab190917316853"
PATCHED_FILE_HASH = "66934370ddc2ec34ab7bfa768d667596fba06f95fc03ef23bcd60cc61e6cfb26"

# Reuse the exact baseline corpus and actual-CLI observation helper without
# changing the frozen baseline runner or its historical measurement hashes.
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("task_identity_baseline", ROOT / "run.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
require = base.require
CHILDREN_QUIESCENT = True


def command(argv, cwd, env, timeout=60):
    """Bound every child and kill its process group before exception cleanup."""
    global CHILDREN_QUIESCENT
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        process = subprocess.Popen(
            list(map(str, argv)), cwd=cwd, env=env, stdin=subprocess.DEVNULL,
            stdout=stdout, stderr=stderr, start_new_session=True,
        )
        CHILDREN_QUIESCENT = False
        try:
            deadline = time.monotonic() + timeout
            while process.poll() is None:
                require(time.monotonic() < deadline, "COMMAND_TIMEOUT")
                require(max(os.fstat(stdout.fileno()).st_size,
                            os.fstat(stderr.fileno()).st_size) <= base.MAX_OUTPUT,
                        "COMMAND_OUTPUT_LIMIT")
                try:
                    process.wait(timeout=0.1)
                except subprocess.TimeoutExpired:
                    pass
            stdout.seek(0)
            stderr.seek(0)
            out, err = stdout.read(base.MAX_OUTPUT + 1), stderr.read(base.MAX_OUTPUT + 1)
            require(max(len(out), len(err)) <= base.MAX_OUTPUT, "COMMAND_OUTPUT_LIMIT")
            CHILDREN_QUIESCENT = True
            return process.returncode, out, err
        except BaseException:
            # Do this even if the direct child just exited: descendants may
            # still share its group. Never restore source before this cleanup.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait(timeout=10)
            CHILDREN_QUIESCENT = True
            raise


base.command = command


def git(source, *arguments):
    code, out, _err = command(["git", *arguments], source, os.environ)
    require(code == 0, "SOURCE_GIT_COMMAND_FAILED")
    return out


def clean_state(source):
    result = base.source_state(source)
    require(git(source, "symbolic-ref", "--short", "HEAD").strip() == b"main", "SOURCE_BRANCH_MISMATCH")
    require(Path(git(source, "rev-parse", "--show-toplevel").decode().strip()).resolve() == source,
            "SOURCE_ROOT_MISMATCH")
    require(not (source / WORK_ITEM).is_symlink(), "SOURCE_FILE_SYMLINK")
    require(base.file_hash(source / WORK_ITEM) == BASE_FILE_HASH, "BASE_FILE_MISMATCH")
    return result


def patched_state(source, patch_bytes, mode):
    require(git(source, "rev-parse", "HEAD").decode().strip() == base.REVISION, "PATCH_HEAD_CHANGED")
    require(git(source, "symbolic-ref", "--short", "HEAD").strip() == b"main", "PATCH_BRANCH_CHANGED")
    require(not git(source, "diff", "--cached", "--binary", "HEAD", "--"), "PATCH_INDEX_CHANGED")
    target = source / WORK_ITEM
    require(not target.is_symlink() and base.file_hash(target) == PATCHED_FILE_HASH, "PATCH_FILE_CHANGED")
    require(stat.S_IMODE(target.stat().st_mode) == mode, "PATCH_FILE_MODE_CHANGED")
    diff = git(source, "diff", "--no-ext-diff", "--no-textconv", "--binary", "--full-index",
               "--diff-algorithm=myers", "--unified=1", "--src-prefix=a/", "--dst-prefix=b/", "HEAD", "--")
    # Git adds an index line and a function heading to an otherwise identical
    # unified patch. Removing only those annotations must reproduce our bytes.
    normalized = "".join(line for line in diff.decode().splitlines(keepends=True)
                         if not line.startswith("index "))
    normalized = re.sub(r"^(@@ [-+0-9, ]+ @@).*$", r"\1", normalized, flags=re.MULTILINE)
    require(normalized.encode() == patch_bytes, "PATCH_DIFF_CHANGED")
    return {"head": base.REVISION, "head_tree": git(source, "rev-parse", "HEAD^{tree}").decode().strip(),
            "branch": "main", "tracked_clean": False, "index_clean": True,
            "changed_file": WORK_ITEM, "changed_file_sha256": PATCHED_FILE_HASH,
            "diff_sha256": base.sha(diff), "diff_utf8": diff.decode(), "exact_patch_equivalent": True}


def build_cli(args, record, replacements):
    env = os.environ.copy()
    removed = [key for key in ("RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "RUSTC_WRAPPER",
                              "RUSTC_WORKSPACE_WRAPPER", "RUSTC_BOOTSTRAP", "ARCANA_GIT_SHA", "ARCANA_GIT_DIRTY")
               if env.pop(key, None) is not None]
    env.update(RUSTC=str(args.rustc), CARGO_TARGET_DIR=str(args.build_dir), CARGO_TERM_COLOR="never")
    record["build_environment"] = {"removed_overrides": removed, "RUSTC": "<RUSTC>",
                                   "CARGO_TARGET_DIR": "<BUILD_DIR>",
                                   "fresh_cli_package": "cargo clean -p arcana-agent forces build.rs to stamp the actual dirty tree"}
    record["commands"] = []
    for label, argv in (
        ("rustc-version", [args.rustc, "--version", "--verbose"]),
        ("cargo-version", [args.cargo, "--version", "--verbose"]),
        ("clean-cli-package", [args.cargo, "clean", "-p", "arcana-agent"]),
        ("build-cli", [args.cargo, "build", "--locked", "-p", "arcana-agent", "--bin", "arcana", "--message-format=json"]),
    ):
        code, out, err = command(argv, args.source_checkout, env, timeout=600 if label == "build-cli" else 60)
        observation = {"label": label, "argv": [base.normalize(str(arg), replacements) for arg in argv],
                       "exit_code": code, "stderr": base.captured(err, replacements)}
        if label == "build-cli":
            messages = [json.loads(line) for line in out.splitlines() if line.strip()]
            observation["stdout"] = {"raw_bytes": len(out), "raw_sha256": base.sha(out),
                                     "retained": "Cargo binary artifact and compiler errors below"}
            observation["compiler_errors"] = [base.normalize(m["message"].get("rendered") or m["message"]["message"], replacements)
                                               for m in messages if m.get("reason") == "compiler-message"
                                               and m.get("message", {}).get("level") == "error"]
        else:
            observation["stdout"] = base.captured(out, replacements)
        record["commands"].append(observation)
        require(code == 0, "BUILD_OR_VERSION_COMMAND_FAILED")
    require(any(m.get("reason") == "build-finished" and m.get("success") for m in messages), "BUILD_NOT_FINISHED")
    artifacts = [m for m in messages if m.get("reason") == "compiler-artifact"
                 and m["target"]["name"] == "arcana" and "bin" in m["target"]["kind"]]
    require(len(artifacts) == 1 and artifacts[0].get("executable"), "BINARY_ARTIFACT_AMBIGUOUS")
    artifact = artifacts[0]
    binary = Path(artifact["executable"]).resolve()
    require(binary.is_relative_to(args.build_dir), "BINARY_OUTSIDE_BUILD")
    require(Path(artifact["manifest_path"]).resolve() == args.source_checkout / "crates/cli/Cargo.toml", "BINARY_SOURCE_MISMATCH")
    code, version, error = command([binary, "version"], args.source_checkout, env)
    require(code == 0 and f"({base.REVISION[:7]}-dirty)" in version.decode() and b"WARNING" in version,
            "BINARY_DIRTY_STAMP_MISMATCH")
    record["binary"] = {"sha256": base.file_hash(binary), "bytes": binary.stat().st_size,
                        "package_id": base.normalize(artifact["package_id"], replacements),
                        "features": artifact["features"], "profile": artifact["profile"],
                        "version": version.decode().strip(), "version_stderr": base.captured(error, replacements),
                        "provenance": "exact baseline plus retained six-line patch, not a released upstream commit"}
    return binary


def run(args, record):
    require(os.name == "posix", "PROCESS_GROUP_PLATFORM_UNSUPPORTED")
    require(not any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                                 "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES")),
            "AMBIENT_GIT_CONTEXT_UNSUPPORTED")
    record["source_before"] = clean_state(args.source_checkout)
    patch_bytes = PATCH.read_bytes()
    require(base.sha(patch_bytes) == PATCH_HASH, "PATCH_ARTIFACT_MISMATCH")
    manifest_raw = base.MANIFEST.read_bytes()
    manifest = json.loads(manifest_raw)
    require(manifest["version"] == 1 and manifest["source_revision"] == base.REVISION, "MANIFEST_PIN_MISMATCH")
    require([case["id"] for case in manifest["cases"]] ==
            ["matching-task-control", "foreign-task-identity", "forbidden-task-control"], "CORPUS_MISMATCH")
    names = {manifest["contract"], manifest["readiness"]}
    names.update(case["task_body"] for case in manifest["cases"])
    payloads = {name: base.fixture_path(name).read_bytes() for name in sorted(names)}
    matching = json.loads(payloads["fixtures/task-matching.json"])
    matching["id"] = "synthetic-task-b"
    require(matching == json.loads(payloads["fixtures/task-foreign.json"]), "UNPAIRED_TASK_FIXTURE")
    runner_hash, helper_hash = base.file_hash(Path(__file__)), base.file_hash(ROOT / "run.py")
    record["inputs"] = {"patch_sha256": PATCH_HASH, "patch_utf8": patch_bytes.decode(),
                        "runner_sha256": runner_hash, "baseline_helper_sha256": helper_hash,
                        "manifest_sha256": base.sha(manifest_raw),
                        "responses": {name: {"raw_utf8": raw.decode(), "bytes": len(raw), "sha256": base.sha(raw)}
                                      for name, raw in payloads.items()},
                        "source_files_before": {name: base.file_hash(args.source_checkout / name) for name in base.SOURCE_FILES}}
    manifest["cases"][1].update(expected_code="WORK_ITEM_IDENTITY_MISMATCH", expected_readiness_requests=0)
    record["expectation_change"] = {"case": "foreign-task-identity", "code": "WORK_ITEM_IDENTITY_MISMATCH",
                                    "readiness_requests": 0, "matching_and_403_controls": "unchanged"}
    replacements = {str(args.source_checkout): "<SOURCE_CHECKOUT>", str(args.build_dir): "<BUILD_DIR>",
                    str(args.cargo): "<CARGO>", str(args.rustc): "<RUSTC>",
                    str(Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo")).resolve()): "<CARGO_HOME>",
                    str(ROOT.parents[1]): "<ARCHITECTURE_CHECKOUT>", str(ROOT.parents[2]): "<WORKSPACE>"}
    mode = stat.S_IMODE((args.source_checkout / WORK_ITEM).stat().st_mode)
    args.build_dir.mkdir(parents=True, exist_ok=True)
    mutation_attempted = False
    with tempfile.TemporaryDirectory(prefix="task-identity-patch-") as temporary:
        saved_patch = Path(temporary) / "identity.patch"
        saved_patch.write_bytes(patch_bytes)
        saved_patch.chmod(0o400)
        try:
            git(args.source_checkout, "apply", "--check", "--whitespace=error-all", str(saved_patch))
            mutation_attempted = True
            git(args.source_checkout, "apply", "--whitespace=error-all", str(saved_patch))
            record["source_with_patch"] = patched_state(args.source_checkout, patch_bytes, mode)
            binary = build_cli(args, record, replacements)
            require(patched_state(args.source_checkout, patch_bytes, mode) == record["source_with_patch"], "SOURCE_CHANGED_DURING_BUILD")
            record["runtime_environment"] = {"strategy": "same isolated normal-CLI environment as the baseline helper",
                                             "inherited_arcana_variables": False, "model_token_present": False,
                                             "production_model_url_override": False, "http_proxy_variables_present": False}
            record["cases"] = []
            for case in manifest["cases"]:
                observed = base.run_case(case, manifest, payloads, binary)
                if case["id"] == "foreign-task-identity":
                    observed["checks"]["contract_status_not_printed"] = not any(
                        line.startswith("contract ") for line in observed["stdout"]["text"].splitlines())
                    observed["checks"]["returned_id_not_logged"] = all(
                        "synthetic-task-b" not in observed[channel]["text"] for channel in ("stdout", "stderr"))
                    observed["expectations_matched"] = all(observed["checks"].values())
                record["cases"].append(observed)
            record["source_after_cases"] = patched_state(args.source_checkout, patch_bytes, mode)
            require(record["source_after_cases"] == record["source_with_patch"], "SOURCE_CHANGED_DURING_CASES")
            require(base.file_hash(binary) == record["binary"]["sha256"] and base.file_hash(Path(__file__)) == runner_hash
                    and base.file_hash(ROOT / "run.py") == helper_hash and PATCH.read_bytes() == patch_bytes
                    and base.MANIFEST.read_bytes() == manifest_raw
                    and all(base.fixture_path(name).read_bytes() == raw for name, raw in payloads.items()),
                    "INPUT_OR_BINARY_CHANGED")
            record["inputs_and_binary_unchanged"] = True
            require(all(case["expectations_matched"] for case in record["cases"]), "OBSERVATION_MISMATCH")
        finally:
            if mutation_attempted:
                try:
                    require(CHILDREN_QUIESCENT, "CHILD_CLEANUP_UNCONFIRMED")
                    # Only the exact six-line patch is ours to reverse. If any
                    # other tracked content, branch or index changes, preserve it.
                    patched_state(args.source_checkout, patch_bytes, mode)
                    git(args.source_checkout, "apply", "--reverse", "--check", str(saved_patch))
                    git(args.source_checkout, "apply", "--reverse", str(saved_patch))
                    restored = clean_state(args.source_checkout)
                    require(restored == record["source_before"], "SOURCE_RESTORATION_MISMATCH")
                    record["source_after_restore"] = restored
                    record["restoration"] = {"status": "restored_exact_baseline", "guard": "unchanged full working diff, index, branch and target bytes"}
                except BaseException:
                    record["restoration"] = {"status": "refused_or_failed", "requires_inspection": True,
                                             "reason": "source or child lifecycle no longer matches the owned patch; no broad reset attempted"}
                    raise
    record["summary"] = {"cases": len(record["cases"]), "expectations_matched": len(record["cases"]),
                         "foreign_identity_refused_before_readiness": True, "accepted_tasks": 0,
                         "upstream_release": False, "authority_integration_closed": False}
    record["status"] = "passed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-checkout", "cargo", "rustc", "build-dir", "report"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args(argv)
    for name, value in vars(args).items():
        setattr(args, name, value.resolve())
    if (args.report.parent != ROOT or not re.fullmatch(r"results-guard(?:-[a-z0-9.]+)+\.json", args.report.name)
            or args.report in (args.cargo, args.rustc) or args.report.is_relative_to(args.source_checkout)
            or args.build_dir.is_relative_to(args.source_checkout) or args.build_dir.is_relative_to(ROOT.parents[1])):
        print(json.dumps({"status": "failed", "code": "OUTPUT_PATH_INVALID"}))
        return 2
    record = {"version": 1, "status": "failed", "source_revision": base.REVISION,
              "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "actual CLI with exact local six-line identity guard; synthetic loopback responses",
              "authority_grant_supplied": False, "production_service_calls": "not configured",
              "model_call_counter": "not measured", "remote_upstream_mutation": False,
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
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        record["failure"] = "HARNESS_INPUT_OR_IO_ERROR"
    record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    args.report.write_text(json.dumps(record, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n")
    print(json.dumps({"status": record["status"], "summary": record.get("summary"),
                      "failure": record.get("failure"), "restoration": record.get("restoration")}))
    return 0 if record["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
