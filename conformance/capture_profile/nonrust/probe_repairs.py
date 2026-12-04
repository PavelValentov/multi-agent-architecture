#!/usr/bin/env python3
"""Check proposed lint repairs in memory and a pure release-note fixture."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import yaml

sys.dont_write_bytecode = True
HEAD = "31b8cbe5ac1a390f503522f694f2d41180d099e7"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--tools-bin", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()
    repo = a.repo.resolve()
    os.environ.clear()
    os.environ.update({"PATH": str(a.tools_bin.resolve()) + ":/usr/local/bin:/usr/bin:/bin",
                       "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"})
    sys.path.insert(0, str(repo / ".github/graph-admission/tools/graph"))
    import shell_source

    def read(path: str) -> str:
        return subprocess.check_output(["git", "-C", str(repo), "show", HEAD + ":" + path]).decode()

    paths = subprocess.check_output(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", HEAD], text=True).splitlines()
    replacements = []
    path = "dev-tools/smoke/arcana-smoke.sh"
    old = read(path)
    new = old.replace("    for i in $(seq 1 50); do", "    for ((i = 0; i < 50; i++)); do")
    replacements.append((path, old, new))
    path = "dev-tools/tests/sec0030-governance-witness-capture.bats"
    old = read(path)
    start, end = old.index("run_capture_xtrace() {"), old.index('\n@test', old.index("run_capture_xtrace() {"))
    before, helper, after = old[:start], old[start:end], old[end:]
    needle = '"$BATS_TEST_TMPDIR/token" "$BATS_TEST_TMPDIR/key" "$CAPTURE_SCRIPT" "$BATS_TEST_TMPDIR/key.pub" "$@"'
    assert helper.count(needle) == 1
    new = before + helper.replace(needle, needle.removesuffix(' "$@"')) + after
    replacements.append((path, old, new))
    path = "dev-tools/tests/sec0030-macos-native-contract.bats"
    old = read(path)
    new = old.replace('CLIENT="$REPO_ROOT/packaging/tests/fixtures/macos-xpc-client.c"\n', '')
    replacements.append((path, old, new))
    syntax = []
    diff = []
    for path, old, new in replacements:
        assert old != new
        verdict, proof = shell_source.syntax(path, new.encode(), paths)
        syntax.append({"path": path, "original_sha256": digest(old.encode()),
                       "proposed_sha256": digest(new.encode()), "native_verdict": verdict,
                       "bash_exit": proof.get("exit_code"), "shellcheck": proof.get("shellcheck"),
                       "remaining_closure_unknown": proof.get("unknown", [])})
        diff.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "a/" + path, "b/" + path))

    lint_diff = "".join(diff)
    workflow_path = ".github/workflows/release.yml"
    workflow_raw = read(workflow_path)
    workflow = yaml.safe_load(workflow_raw)
    steps = [s for job in workflow["jobs"].values() for s in job.get("steps", [])]
    original = next(s["run"] for s in steps if s.get("name") == "Extract the release notes for this tag from the changelog")
    needle = original[original.index("! grep"):original.index('\ncat "$notes"')]
    assert needle in original
    replacement = """internal_id_pattern='\\b[A-Z]{2,8}-[0-9]{4}\\b'
public_id_pattern='\\b(RUSTSEC|GHSA|CVE)-'
while IFS= read -r line || [ -n "$line" ]; do
  if [[ "$line" =~ $internal_id_pattern ]] && ! [[ "$line" =~ $public_id_pattern ]]; then
    printf '%s\\n' 'internal tracking identifier in release notes' >&2
    exit 1
  fi
done < "$notes"
""".rstrip("\n")
    proposed = original.replace(needle, replacement)
    old_snippet = "".join("          " + line for line in original.splitlines(keepends=True))
    new_snippet = "".join("          " + line for line in proposed.splitlines(keepends=True))
    assert workflow_raw.count(old_snippet) == 1
    proposed_workflow = workflow_raw.replace(old_snippet, new_snippet)
    diff.extend(difflib.unified_diff(workflow_raw.splitlines(True), proposed_workflow.splitlines(True),
                                    "a/" + workflow_path, "b/" + workflow_path))
    release = []
    cases = {
        "ordinary_notes": "Ordinary public release notes.\n",
        "forbidden_identifier": "Internal reference ARAS-1234 must be rejected.\n",
        "public_advisory": "Public advisory RUSTSEC-2026-0001.\n",
        "existing_whole_line_exemption": "RUSTSEC-2026-0001 and ARAS-1234 on the same line.\n",
        "long_forbidden_input": "Internal reference ARAS-1234.\n" * 5000,
    }
    for name, body in cases.items():
        row = {"case": name, "notes_bytes": len(body.encode()), "notes_sha256": digest(body.encode())}
        for label, script in (("original", original), ("proposed", proposed)):
            with tempfile.TemporaryDirectory(prefix="release-note-static-probe-") as td:
                root = Path(td)
                (root / "CHANGELOG.md").write_text("## [0.2.0]\n" + body + "\n## [0.1.0]\nOlder.\n")
                env = {**os.environ, "GITHUB_REF_NAME": "v0.2.0", "RUNNER_TEMP": td}
                run = subprocess.run(["bash", "--noprofile", "--norc", "-c", script], cwd=root, env=env,
                                     capture_output=True, timeout=10)
                row[label] = {"exit_code": run.returncode, "stdout_bytes": len(run.stdout),
                              "stdout_sha256": digest(run.stdout), "stderr": run.stderr.decode(),
                              "emitted_forbidden_identifier": b"ARAS-1234" in run.stdout}
        release.append(row)
    report = {"schema": "ProposedNonRustRepairProbes/v1", "source_commit": HEAD,
              "candidate_source_changed": False, "syntax_proposals": syntax,
              "release_note_block": {"source_path": workflow_path, "source_sha256": digest(workflow_raw.encode()),
                                     "original_block": original, "proposed_block": proposed,
                                     "cases": release},
              "limits": ["Proposed edits exist only in memory and this patch artifact",
                         "No Bats suite or complete workflow was executed by these probes",
                         "Whole-line public-advisory exemption remains unchanged and is not endorsed as a stronger policy",
                         "These observations cannot change the unchanged candidate's native refusals"]}
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / "proposed-lint-repairs.patch").write_text(lint_diff)
    (a.out_dir / "proposed-repairs.patch").write_text("".join(diff))
    (a.out_dir / "repair-probes.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"syntax": [(r["path"], r["shellcheck"]["verdict"], r["native_verdict"]) for r in syntax],
                      "release": [(r["case"], r["original"]["exit_code"], r["proposed"]["exit_code"]) for r in release]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
