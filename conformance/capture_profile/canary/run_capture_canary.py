#!/usr/bin/env python3
"""Run a source-bound fixture through the unchanged public process observer.

This is an authored driver, not the absent deploy_gate.py CLI. It freezes each
plan before invoking native process_observation.run(), derives entity verdicts
from that returned observation, and asks canary_evidence.consume() to validate
the complete plan/result/source package. Local validation does not commit or
admit the result. A separate zero-test control intentionally fails the same
source-derived assertions despite a successful process exit.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

sys.dont_write_bytecode = True


COMMIT = "31b8cbe5ac1a390f503522f694f2d41180d099e7"
ENTITY = "code_unit:crates/cli/src/work_item/tests/capture_audit_tests.rs"
TEST = "work_item::capture::audit_tests::selected_capture_is_independent_of_global_log_and_legacy_routing"
OWNER = "multi-agent-architecture fixture observation"
EXPECT = {
    "exit_codes": [0],
    "stdout_contains": [
        "running 1 test",
        "test result: ok. 1 passed; 0 failed; 0 ignored;",
        '"case":"cold-shared-canary-and-legacy-routing"',
        '"cold_global_offset":null',
        '"cold_selected_offset":0',
        '"cold_selected_unbounded":false',
        '"global_canary_unchanged_by_selected_run":true',
        '"legacy_shared_log_grew":true',
        '"captures_unchanged_after_global_append_and_removal":true',
        '"protected_after_sha256":"sha256:dc1696174fd59d6f727b1edf046382da3d214f3456bd2fa6bbd55eca54274c4f"',
        '"task_acceptance":"not_assessed"',
    ],
    "stderr_contains": [],
}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def freeze(path, value):
    raw = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return raw


def git(repo, *args, binary=False):
    proc = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "-C", str(repo), *args],
        env={"PATH": "/usr/local/bin:/usr/bin:/bin", "GIT_OPTIONAL_LOCKS": "0"},
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        check=True, timeout=30,
    )
    return proc.stdout if binary else proc.stdout.decode().strip()


def source_snapshot(repo, commit):
    if git(repo, "rev-parse", "HEAD") != commit:
        raise ValueError("source checkout HEAD must equal the measured content commit")
    if git(repo, "status", "--porcelain=v1", "--untracked-files=normal"):
        raise ValueError("source checkout must be clean before/after this fixture")
    object_format = git(repo, "rev-parse", "--show-object-format")
    if object_format not in ("sha1", "sha256"):
        raise ValueError("unsupported source object format")
    entries = []
    for entry in git(repo, "ls-tree", "-rz", "--full-tree", commit, binary=True).split(b"\0"):
        if not entry:
            continue
        header, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = header.decode().split()
        rel = raw_path.decode()
        path = repo / rel
        info = path.lstat()
        if kind != "blob" or mode not in ("100644", "100755") or not stat.S_ISREG(info.st_mode):
            raise ValueError("fixture source closure must contain only tracked regular files: " + rel)
        data = path.read_bytes()
        actual_oid = hashlib.new(object_format, b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        executable = bool(info.st_mode & 0o111)
        if actual_oid != oid or executable != (mode == "100755"):
            raise ValueError("checkout bytes/mode differ from measured Git source: " + rel)
        entries.append({"path": rel, "mode": mode, "git_blob": oid, "sha256": sha(data), "bytes": len(data)})
    index = Path(git(repo, "rev-parse", "--git-path", "index"))
    if not index.is_absolute():
        index = repo / index
    return {
        "commit": commit, "tree": git(repo, "rev-parse", commit + "^{tree}"),
        "symbolic_head": git(repo, "rev-parse", "--symbolic-full-name", "HEAD"),
        "git_index_sha256": sha(index.read_bytes()), "tracked_files": entries,
    }


def external_entry(path, observer):
    path = Path(path).resolve(strict=True)
    digest, _ = observer.file_digest(path)
    return {"path": str(path), "sha256": digest, "attribution": {
        "kind": "system_executable", "source_id": str(path), "version": "sha256:" + digest,
    }}


def build_artifact_binding(raw, repo, executable):
    events = []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeDecodeError):
            continue
        if isinstance(event, dict):
            events.append(event)
    finished = [event for event in events if event.get("reason") == "build-finished"]
    if not finished or finished[-1].get("success") is not True:
        raise ValueError("build evidence lacks Cargo's successful build-finished event")
    matches = [event for event in events if event.get("reason") == "compiler-artifact"
               and event.get("executable") == str(executable)
               and event.get("profile", {}).get("test") is True
               and event.get("target", {}).get("name") == "arcana_cli"
               and event.get("target", {}).get("kind") == ["lib"]
               and event.get("target", {}).get("src_path") == str(repo / "crates/cli/src/lib.rs")]
    if len(matches) != 1:
        raise ValueError("build evidence must identify exactly one matching CLI unit-test binary")
    match = matches[0]
    return {key: match[key] for key in ("package_id", "target", "profile", "executable", "fresh")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--executable", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--commit", default=COMMIT)
    parser.add_argument("--build-evidence", type=Path, required=True)
    args = parser.parse_args()
    repo = args.repo.resolve(strict=True)
    executable = args.executable.resolve(strict=True)
    output = args.output.resolve()
    if output == repo or repo in output.parents:
        raise ValueError("fixture output must be outside source checkout")
    output.mkdir(parents=True, exist_ok=False)
    before = source_snapshot(repo, args.commit)
    graph_tools = repo / ".github/graph-admission/tools/graph"
    sys.path.insert(0, str(graph_tools))
    observer = importlib.import_module("process_observation")
    consumer = importlib.import_module("canary_evidence")
    build_bytes = args.build_evidence.read_bytes()
    build_path = args.build_evidence.resolve(strict=True)
    # The native consumer authenticates Git/plan/input consistency, not this
    # build record's issuer. Preserve the original record as separate provenance.
    build_identity = {"path": str(build_path), "sha256": sha(build_bytes), "bytes": len(build_bytes),
                      "artifact_binding": build_artifact_binding(build_bytes, repo, executable)}

    # The exact test forks itself; its ordinary dynamic loader dependencies are
    # included as byte-pinned inputs. No claim is made that this is a hostile-code
    # sandbox or a complete syscall trace.
    ldd = subprocess.run(["/usr/bin/ldd", str(executable)], check=True,
        env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, timeout=30)
    libraries = sorted(set(re.findall(rb"(/[A-Za-z0-9_./+\-]+)\s+\(", ldd.stdout)))
    external = [external_entry(executable, observer)]
    external.extend(external_entry(Path(p.decode()), observer) for p in libraries)
    files = [{"path": str(repo / e["path"]), "sha256": e["sha256"],
              "attribution": {"kind": "product_source"}} for e in before["tracked_files"]]
    files.extend(external)
    files = list({item["path"]: item for item in files}.values())
    freeze(output / "source-before.json", before)
    (output / "ldd.stdout.txt").write_bytes(ldd.stdout)
    (output / "ldd.stderr.txt").write_bytes(ldd.stderr)
    tmp = output / "fixture-temporary"
    tmp.mkdir()
    os.environ.clear()
    os.environ.update(PATH="/usr/bin:/bin", TMPDIR=str(tmp), PYTHONDONTWRITEBYTECODE="1")
    results = []
    for name, selector in (("routing", TEST), ("zero-test-control", TEST + "__absent_control")):
        directory = output / name
        directory.mkdir()
        source = {
            "schema": "MeasuredGitSource/v1", "commit": before["commit"], "tree": before["tree"],
            "dirty": False, "repository_path": str(repo), "captured_at_utc": stamp(),
            "producer": "run_capture_canary.py using unchanged public process_observation.run",
            "producer_sha256": sha(Path(__file__).read_bytes()),
            "native_observer_sha256": sha((graph_tools / "process_observation.py").read_bytes()),
            "build_evidence": build_identity,
            "source_snapshot_sha256": sha((output / "source-before.json").read_bytes()),
            "execution_scope": "One native fixture; writes temporary test-owned directories; no service deployment or live task",
        }
        source_bytes = freeze(directory / "source.json", source)
        subject = {"schema": "GitCanarySubject/v1", "commit": before["commit"], "tree": before["tree"],
                   "evidence": {"path": "source.json", "sha256": sha(source_bytes), "source_field": "commit"}}
        probe = {
            "id": "capture-audit-" + name, "kind": "process",
            "argv": [str(executable), "--exact", selector, "--nocapture", "--test-threads=1"],
            "cwd": ".", "env_keys": ["PATH", "TMPDIR"], "timeout_seconds": 60,
            "capture_limit_bytes": 1024 * 1024, "expect": EXPECT,
            "executable_sha256": observer.file_digest(executable)[0], "execution_files": files,
            "artifacts": [], "entities": [ENTITY], "mutating": True,
        }
        plan = {
            "schema": "CanaryPlan/v2", "id": "capture-audit-routing-" + name,
            "owner": OWNER, "environment": "isolated-local-native-fixture", "read_only": False,
            "producer_repository": str(repo), "subject": subject, "probes": [probe],
            "scope": "The fixture creates and removes temporary files; protected product source is unchanged",
            "expectations_origin": "Frozen from source assertions and one-test libtest contract before execution",
        }
        plan_errors = observer.plan_errors(plan)
        if plan_errors:
            raise ValueError("invalid frozen plan: " + repr(plan_errors))
        plan_bytes = freeze(directory / "plan.json", plan)
        observation = observer.run(probe, repo)
        after = source_snapshot(repo, args.commit)
        source_errors = [] if after == before else ["source/index/head changed during native fixture"]
        # The native observation, not an authored pass constant, supplies every
        # outcome. The consumer independently recomputes it from the frozen plan.
        result = {
            "schema": "CanaryResult/v2", "environment": plan["environment"], "phase": "post",
            "plan": {"id": plan["id"], "path": "plan.json", "digest": "sha256:" + sha(plan_bytes)},
            "read_only": False, "mutating_owner": OWNER, "subject": subject,
            "captured_at_utc": stamp(), "resident_version": "local-fixture-driver/v1", "model": None,
            "source_binding_errors": source_errors, "probes": [observation],
            "entity_verdicts": [{"entity": ENTITY, "verdict": observation["outcome"],
                                 "probe_ids": [probe["id"]], "reason": observation["reason"]}],
        }
        freeze(directory / "result.json", result)
        rows, errors, _ = consumer.consume(directory / "result.json", repo, args.commit)
        validation = {"consumer": "unchanged public canary_evidence.consume (producer-side layout)",
                      "rows": rows, "errors": errors, "committed_at_head": False,
                      "eligible_admission_claimed": False, "source_state_unchanged": after == before,
                      "plan_bytes_unchanged": (directory / "plan.json").read_bytes() == plan_bytes,
                      "outcome": observation["outcome"], "termination": observation["termination"]}
        freeze(directory / "validation.json", validation)
        results.append({"name": name, **validation})
    after = source_snapshot(repo, args.commit)
    freeze(output / "source-after.json", after)
    freeze(output / "summary.json", {"results": results, "source_unchanged": before == after,
                                    "plan_was_frozen_before_execution": True,
                                    "module_source": str(graph_tools), "build_evidence": build_identity})
    print(json.dumps({"output": str(output), "results": [{"name": r["name"], "outcome": r["outcome"],
                      "errors": r["errors"]} for r in results], "source_unchanged": before == after}))
    expected = {"routing": "verified", "zero-test-control": "failed"}
    return 0 if before == after and all(not r["errors"] and r["outcome"] == expected[r["name"]] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
