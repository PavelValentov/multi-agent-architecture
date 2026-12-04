#!/usr/bin/env python3
"""Run the declared local caller suites for one immutable PR299 source tree.

This is an external measurement harness, not an admission-policy change. The
scope document enumerates both executable suites and missing/unsupported ones.
Child stdout/stderr are inherited without parsing, rewriting, or fabricated
test totals. Run through verify.py for its 7200-second process-group bound.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time


HERE = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def inventory(repo: Path) -> dict:
    """Inventory tracked suite declarations; lexical counts are not executions."""
    paths = sorted(filter(None, git(repo, "ls-files", "-z").split("\0")))
    bats, python_tests, selftest_cli, rust_test_sources = [], [], [], []
    for path in paths:
        if not path.endswith((".bats", ".py", ".rs")):
            continue
        source = (repo / path).read_text(encoding="utf-8")
        item = {"path": path, "sha256": sha256(repo / path)}
        if path.endswith(".bats"):
            names = re.findall(r'^\s*@test\s+"([^"\n]+)"', source, re.MULTILINE)
            bats.append({**item, "test_names": names, "declared_count": len(names)})
        elif path.endswith(".py"):
            parsed = ast.parse(source, filename=path)
            names = [node.name for node in ast.walk(parsed)
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and node.name.startswith("test_")]
            if names:
                python_tests.append({**item, "test_function_names": names,
                                     "declared_count": len(names)})
            if any(isinstance(node, ast.Constant) and node.value == "--selftest"
                   for node in ast.walk(parsed)):
                selftest_cli.append(item)
        elif (re.search(r"#\[\s*(?:test|tokio::test|cfg\(test\))", source)
              or "tests" in Path(path).parts):
            rust_test_sources.append(item)
    return {
        "bats": bats,
        "bats_file_count": len(bats),
        "bats_declared_test_count": sum(row["declared_count"] for row in bats),
        "python_test_functions": python_tests,
        "selftest_cli_sources": selftest_cli,
        "rust_test_source_candidates": rust_test_sources,
        "inventory_limit": "Tracked declarations and lexical Rust candidates; no execution or semantic file-coverage claim.",
    }


def validate_source(repo: Path, scope: dict) -> dict:
    expected = scope["source"]
    actual = {"commit": git(repo, "rev-parse", "HEAD"),
              "tree": git(repo, "rev-parse", "HEAD^{tree}")}
    if actual != {key: expected[key] for key in actual}:
        raise ValueError("source HEAD/tree differs from the declared candidate")
    for args in (("diff", "--quiet"), ("diff", "--cached", "--quiet")):
        if subprocess.run(["git", "-C", str(repo), *args], check=False).returncode:
            raise ValueError("tracked source or index is dirty before measurement")
    observed = inventory(repo)
    if observed != scope["tracked_suite_inventory"]:
        raise ValueError("tracked suite inventory differs from the source-bound declaration")
    return actual


def binary_observation(repo: Path, relative: str) -> dict:
    path = repo / relative
    if path.is_symlink() or not path.is_file() or not os.access(path, os.X_OK):
        raise ValueError(f"required native build output is not a regular executable: {relative}")
    return {"path": relative, "sha256": sha256(path), "bytes": path.stat().st_size}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--inventory-only", action="store_true",
                        help="validate the exact source and print declarations; execute no suites")
    args = parser.parse_args()
    repo = args.repo.resolve()
    scope = json.loads((HERE / "suite-scope.json").read_text(encoding="utf-8"))
    try:
        actual = validate_source(repo, scope)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"ROOT_SUITE_NOT_MEASURED: {error}", file=sys.stderr, flush=True)
        return 127
    identity = {
        "source": actual,
        "external_inputs": {name: sha256(HERE / name) for name in
                            ("root_suite.py", "suite-scope.json", "verify-profile.json")},
        "qualification": scope["qualification"],
    }
    print(json.dumps(identity, sort_keys=True), flush=True)
    if args.inventory_only:
        print(json.dumps({"inventory": scope["tracked_suite_inventory"],
                          "commands": scope["execution_plan"],
                          "unexecuted_scopes": scope["unexecuted_scopes"]}, indent=2), flush=True)
        return 0

    # The lifecycle permission control is meaningful only for an unprivileged
    # Unix user. Do not claim that root's bypass of mode bits tests that control.
    if sys.platform != "linux" or not hasattr(os, "geteuid") or os.geteuid() == 0:
        print("ROOT_SUITE_NOT_MEASURED: this profile requires unprivileged Linux", file=sys.stderr, flush=True)
        return 127
    env = dict(os.environ)
    env.update(scope["environment_overrides"])
    results: dict[str, int] = {}
    for step in scope["execution_plan"]:
        name, argv = step["id"], step["argv"]
        if any(results.get(dependency) != 0 for dependency in step.get("requires", [])):
            results[name] = 127
            print(f"ROOT_SUITE_NOT_RUN {name}: prerequisite did not succeed", flush=True)
            continue
        print(f"ROOT_SUITE_BEGIN {name}: {shlex.join(argv)}", flush=True)
        started = time.monotonic()
        try:
            # Retain verify.py's owning process group so its timeout terminates
            # the whole job. No shell interpolation and no output rewriting.
            result = subprocess.run(argv, cwd=repo, env=env, check=False)
            code = result.returncode
            if code == 0 and step.get("native_output"):
                print(json.dumps({"native_output": binary_observation(repo, step["native_output"])},
                                 sort_keys=True), flush=True)
        except (OSError, ValueError) as error:
            print(f"ROOT_SUITE_EXECUTION_ERROR {name}: {error}", file=sys.stderr, flush=True)
            code = 127
        results[name] = code
        print(f"ROOT_SUITE_END {name}: exit={code} seconds={time.monotonic() - started:.3f}", flush=True)
    # verify.py distinguishes unavailable/timeout from a genuine failed command.
    # A missing early runner must not conceal a later observed test failure.
    failures = [code if code > 0 else 128 - code for code in results.values()
                if code not in (0, 124, 127)]
    final_code = failures[0] if failures else (124 if 124 in results.values()
                                             else 127 if 127 in results.values() else 0)
    print(json.dumps({"command_exit_codes": results, "exit_code": final_code,
                      "no_affirmative_admission": True}, sort_keys=True), flush=True)
    return final_code


if __name__ == "__main__":
    raise SystemExit(main())
