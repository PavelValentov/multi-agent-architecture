#!/usr/bin/env python3
"""Measure unchanged PR299 shell/workflow verifiers; never execute caller scripts."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import time

sys.dont_write_bytecode = True
HEAD = "31b8cbe5ac1a390f503522f694f2d41180d099e7"
BASE = "6df7a605e608c68e031e5d11323b29e70058c4bf"
PINS = {
    "shellcheck": "4da528ddb3a4d1b7b24a59d4e16eb2f5fd960f4bd9a3708a15baddbdf1d5a55b",
    "actionlint": "c872d6db8c6bf83a8eaa704fc93999f027d55dffbc63b8a6abdccb47df5f4cd4",
}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--tools-bin", type=Path, required=True)
    ap.add_argument("--graph", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    repo, toolbin = args.repo.resolve(), args.tools_bin.resolve()

    def git(*argv: str) -> bytes:
        return subprocess.check_output(["git", "-C", str(repo), *argv])

    def snapshot() -> dict:
        paths = git("ls-files", "-z").decode().strip("\0").split("\0")
        rows = []
        for rel in paths:
            p = repo / rel
            data = os.readlink(p).encode() if p.is_symlink() else p.read_bytes()
            rows.append([rel, stat.S_IMODE(p.lstat().st_mode), digest(data)])
        index = Path(git("rev-parse", "--path-format=absolute", "--git-path", "index").decode().strip())
        return {
            "head": git("rev-parse", "HEAD").decode().strip(),
            "branch_or_detached_HEAD": git("rev-parse", "--abbrev-ref", "HEAD").decode().strip(),
            "index_sha256": digest(index.read_bytes()),
            "tracked_files": len(rows),
            "tracked_bytes_and_modes_sha256": digest(json.dumps(rows, separators=(",", ":")).encode()),
        }

    started = datetime.now(timezone.utc).isoformat()
    before = snapshot()
    archive = git("archive", "--format=tar", HEAD)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tf:
        files = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
    bundle = ".github/graph-admission/"
    module_bindings = {}
    for rel, raw in files.items():
        if rel.startswith(bundle) and rel.endswith(".py"):
            if (repo / rel).read_bytes() != raw:
                raise RuntimeError("local measurement module differs from candidate: " + rel)
            module_bindings[rel] = digest(raw)

    tools = {}
    for name, expected in PINS.items():
        binary = toolbin / name
        measured = digest(binary.read_bytes())
        if measured != expected:
            raise RuntimeError("pinned tool mismatch: " + name)
        argv = [str(binary), "--version" if name == "shellcheck" else "-version"]
        run = subprocess.run(argv, capture_output=True, check=True)
        tools[name] = {"path": str(binary), "sha256": measured,
                       "version_argv": argv, "version_stdout": run.stdout.decode(),
                       "version_stderr": run.stderr.decode()}

    # No inherited secrets/configuration are forwarded into analyzer subprocesses.
    controlled_env = {"PATH": str(toolbin) + ":/usr/local/bin:/usr/bin:/bin",
                      "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
    os.environ.clear()
    os.environ.update(controlled_env)
    sys.path.insert(0, str(repo / bundle / "tools/graph"))
    import build_graph
    import impact_pair
    import shell_source
    import workflow_config

    graph_raw = args.graph.read_bytes()
    graph = json.loads(graph_raw)
    nodes = graph["nodes"]
    tree = build_graph.Tree(files, {"source_commit": HEAD})
    deployables = {n["path"]: n for n in nodes if n["type"] == "deployable_unit"}
    targets = [n for n in nodes if n.get("kind") in shell_source.KINDS | {"workflow_configuration"}]
    for node in targets:
        if node["content_hash"] != "sha256:" + digest(files[node["path"]]):
            raise RuntimeError("retained graph does not bind exact target source: " + node["path"])

    shell, workflow = [], []
    for node in sorted(targets, key=lambda n: n["path"]):
        path, raw = node["path"], files[node["path"]]
        t0 = time.monotonic()
        common = {"entity": node["id"], "path": path,
                  "source_sha256": digest(raw), "graph_attrs": node.get("attrs", {})}
        if node.get("kind") in shell_source.KINDS:
            verdict, proof = shell_source.syntax(path, raw, list(files))
            shell.append({**common, "verdict": verdict, "raw_proof": proof,
                          "elapsed_seconds": round(time.monotonic() - t0, 6)})
        else:
            shape = workflow_config.validate(raw)
            native_verdict, proof = workflow_config.native_fitness(path, raw, str(toolbin / "actionlint"))
            unknown = node.get("attrs", {}).get("shell_unknown", [])
            config_verdict = "not_measured" if shape[0] == "verified" and unknown else shape[0]
            workflow.append({**common, "bounded_shape_verdict": shape[0], "bounded_shape_reason": shape[1],
                             "config_schema_verdict": config_verdict,
                             "native_fitness_verdict": native_verdict, "raw_native_proof": proof,
                             "elapsed_seconds": round(time.monotonic() - t0, 6)})

    javascript = []
    for path in sorted(p for p in files if p.startswith(bundle) and p.endswith(".cjs")):
        project = impact_pair.type_project_of(path, deployables, tree)
        javascript.append({"path": path, "source_sha256": digest(files[path]),
                           "selected_project": project, "type_check_executed": False,
                           "verdict": "not_measured",
                           "reason": "No attributed compiler project at this source; profile configuration cannot create graph ownership"})

    after = snapshot()
    report = {
        "schema": "CaptureNonRustVerificationDiagnostic/v1", "started_at_utc": started,
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_repository": "Arcanada-one/arcana-agent-system", "base": BASE, "head": HEAD,
        "head_tree": git("rev-parse", HEAD + "^{tree}").decode().strip(),
        "retained_graph_sha256": digest(graph_raw), "module_sha256": module_bindings,
        "python": {"executable": sys.executable, "version": sys.version,
                   "sha256": digest(Path(sys.executable).read_bytes())},
        "environment": controlled_env, "tools": tools,
        "shell": shell, "workflows": workflow, "javascript": javascript,
        "summary": {
            "shell_syntax": dict(Counter(r["verdict"] for r in shell)),
            "shellcheck": dict(Counter(r["raw_proof"].get("shellcheck", {}).get("verdict", "absent") for r in shell)),
            "workflow_shape": dict(Counter(r["bounded_shape_verdict"] for r in workflow)),
            "workflow_config_schema": dict(Counter(r["config_schema_verdict"] for r in workflow)),
            "workflow_native_fitness": dict(Counter(r["native_fitness_verdict"] for r in workflow)),
            "shell_entities_with_unknown_closure": sum(bool(r["graph_attrs"].get("shell_unknown")) for r in shell),
            "bats_test_inventory": sum(len(r["graph_attrs"].get("shell_test_inventory", [])) for r in shell),
        },
        "source_preservation": {"before": before, "after": after, "identical": before == after},
        "limits": ["No shell caller, Bats test, workflow or broker operation was executed",
                   "Only unchanged native source-validation functions and pinned linters ran",
                   "This is diagnostic evidence, not a ChangeAdmissionReceipt or task-run authority",
                   "Native verifier output truncation, where present, is preserved exactly"],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"summary": report["summary"], "source_preserved": before == after}))
    return 0 if before == after else 1


if __name__ == "__main__":
    raise SystemExit(main())
