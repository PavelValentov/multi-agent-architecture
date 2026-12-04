#!/usr/bin/env python3
"""Replay only the three failed governance-capture fixture tests, without network."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HEAD = "31b8cbe5ac1a390f503522f694f2d41180d099e7"
TEST = "dev-tools/tests/sec0030-governance-witness-capture.bats"
FILTER = ("^(captures, validates, signs, and posts an exact governance witness|"
          "disables inherited xtrace before reading or expanding credentials|"
          "disables operator curl configuration before injecting authorization)$")


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--preflight", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args()
    repo, output = a.repo.resolve(), a.out_dir.resolve()
    output.mkdir(parents=True, exist_ok=False)
    preflight_raw = a.preflight.read_bytes()
    preflight = json.loads(preflight_raw)
    env = preflight["environment"]
    assert preflight["head"] == HEAD
    assert subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], env=env).decode().strip() == HEAD

    driver = Path(__file__).resolve().parents[2] / "measure.py"
    spec = importlib.util.spec_from_file_location("capture_profile_driver", driver)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    before = module.snapshot(repo, env)
    assert not before["status"]
    source = {}
    for path in (TEST, "dev-tools/sec0030-governance-witness-capture.sh",
                 "dev-tools/sec0030-governance-witness-verify.sh", "dev-tools/sec0030-ssh-sign-from-fd.py"):
        raw = (repo / path).read_bytes()
        exact = subprocess.check_output(["git", "-C", str(repo), "show", HEAD + ":" + path], env=env)
        assert raw == exact
        source[path] = {"bytes": len(raw), "sha256": digest(raw)}

    tools = {}
    for name in ("bats", "bash", "python3", "jq", "ssh-keygen", "timeout", "curl"):
        path = shutil.which(name, path=env["PATH"])
        if path:
            real = Path(path).resolve()
            tools[name] = {"path": str(real), "sha256": digest(real.read_bytes())}
        else:
            tools[name] = {"available": False}
    argv = ["bats", "--formatter", "tap", "--print-output-on-failure", "--filter", FILTER, TEST]
    started = datetime.now(timezone.utc).isoformat()
    tick = time.monotonic()
    process = subprocess.Popen(argv, cwd=repo, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=180)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate()
    after = module.snapshot(repo, env)
    streams = {}
    for name, raw in (("stdout", stdout), ("stderr", stderr)):
        # Retain ordinary diagnostics exactly. Never publish generated fixture private keys.
        secret = re.search(rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----", raw)
        streams[name] = {"bytes": len(raw), "sha256": digest(raw), "withheld_private_key_material": bool(secret)}
        if not secret:
            (output / (name + ".txt")).write_bytes(raw)
            streams[name]["path"] = name + ".txt"
    record = {"schema": "GovernanceCaptureBatsDiagnostic/v1", "head": HEAD,
              "argv": argv, "cwd": str(repo), "started_at_utc": started,
              "finished_at_utc": datetime.now(timezone.utc).isoformat(),
              "duration_seconds": round(time.monotonic() - tick, 3),
              "exit_code": process.returncode, "timed_out": timed_out,
              "environment": env, "environment_from_preflight_sha256": digest(preflight_raw),
              "source_files": source, "tools": tools, "streams": streams,
              "source_preservation": {"head_before": before["head"], "head_after": after["head"],
                                      "tracked_files": len(before["tracked_files"]),
                                      "comparison": {key: before[key] == after[key] for key in before},
                                      "unchanged": before == after},
              "scope": "Three exact original Bats tests only; their original fixture curl/date commands and disposable synthetic credentials; no real outbound request or source mutation.",
              "first_full_profile_result_preserved": True}
    (output / "diagnostic.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"exit_code": process.returncode, "timed_out": timed_out,
                      "source_unchanged": before == after, "streams": streams}))
    return 0 if before == after and not timed_out else 1


if __name__ == "__main__":
    raise SystemExit(main())
