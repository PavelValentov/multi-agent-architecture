#!/usr/bin/env python3
"""Measure memfd/seal APIs and the same three fixture tests under system Python."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import time

HEAD = "31b8cbe5ac1a390f503522f694f2d41180d099e7"
SOURCE = (
    "dev-tools/tests/sec0030-governance-witness-capture.bats",
    "dev-tools/sec0030-governance-witness-capture.sh",
    "dev-tools/sec0030-governance-witness-verify.sh",
    "dev-tools/sec0030-ssh-sign-from-fd.py",
)
FILTER = (
    "^(captures, validates, signs, and posts an exact governance witness|"
    "disables inherited xtrace before reading or expanding credentials|"
    "disables operator curl configuration before injecting authorization)$"
)
CAPABILITY = r'''import fcntl,hashlib,json,os,sys
names=("F_ADD_SEALS","F_GET_SEALS","F_SEAL_SEAL","F_SEAL_SHRINK","F_SEAL_GROW","F_SEAL_WRITE")
x={"version":sys.version,"executable":sys.executable,"fcntl_file":getattr(fcntl,"__file__",None),"constants":{k:getattr(fcntl,k,None) for k in names},"memfd_create":hasattr(os,"memfd_create"),"mfd_allow_sealing":getattr(os,"MFD_ALLOW_SEALING",None)}
if x["fcntl_file"]: x["fcntl_sha256"]=hashlib.sha256(open(x["fcntl_file"],"rb").read()).hexdigest()
if all(hasattr(fcntl,k) for k in names) and x["memfd_create"]:
 try:
  fd=os.memfd_create("nonsecret-capability-probe",os.MFD_ALLOW_SEALING); os.write(fd,b"fixture"); seals=fcntl.F_SEAL_SEAL|fcntl.F_SEAL_SHRINK|fcntl.F_SEAL_GROW|fcntl.F_SEAL_WRITE; fcntl.fcntl(fd,fcntl.F_ADD_SEALS,seals); observed=fcntl.fcntl(fd,fcntl.F_GET_SEALS); x["seal_probe"]={"requested":seals,"observed":observed,"equal":seals==observed}; os.close(fd)
 except OSError as e: x["seal_probe"]={"error":repr(e),"errno":e.errno}
else: x["seal_probe"]={"skipped":"Missing interpreter API"}
print(json.dumps(x))
'''


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, required=True)
    ap.add_argument("--preflight", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()
    output = args.out_dir.resolve()
    output.mkdir(parents=True, exist_ok=False)
    preflight_raw = args.preflight.read_bytes()
    env = json.loads(preflight_raw)["environment"]
    repo = args.repo.resolve()
    selected = "/usr/bin/python3"
    interpreters = [
        "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3",
        selected,
    ]
    (output / "capability-probe.py").write_text(CAPABILITY)
    capabilities = []
    for interpreter in interpreters:
        result = subprocess.run([interpreter, "-B", "-c", CAPABILITY], env=env,
                                capture_output=True, text=True, timeout=15)
        capabilities.append({
            "argv": [interpreter, "-B", "-c", CAPABILITY],
            "interpreter_real_path": str(Path(interpreter).resolve()),
            "interpreter_sha256": digest(Path(interpreter).read_bytes()),
            "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr,
        })
    (output / "interpreter-capabilities.json").write_text(json.dumps({
        "schema": "MemfdSealCapabilityDiagnostic/v1",
        "preflight_sha256": digest(preflight_raw),
        "environment": env,
        "capability_probe_sha256": digest(CAPABILITY.encode()),
        "observations": capabilities,
        "scope": "No keys, credentials, sockets, network requests, source edits or privilege changes; only disposable nonsecret memfd bytes.",
    }, indent=2) + "\n")
    result = json.loads(capabilities[1]["stdout"])
    assert result["seal_probe"]["equal"], "System Python must support actual sealing before the fixture replay"

    # Export only four pinned public fixture/source files. The shared checkout may
    # advance to a receipt-record commit while this independent probe runs.
    with tempfile.TemporaryDirectory(prefix="capture-bats-python-probe-") as scratch:
        scratch = Path(scratch)
        source = scratch / "source"
        manifest = {}
        for path in SOURCE:
            raw = subprocess.check_output(["git", "-C", str(repo), "show", HEAD + ":" + path], env=env)
            item = source / path
            item.parent.mkdir(parents=True, exist_ok=True)
            item.write_bytes(raw)
            mode = subprocess.check_output(["git", "-C", str(repo), "ls-tree", HEAD, "--", path], env=env).split()[0]
            item.chmod(0o755 if mode == b"100755" else 0o644)
            manifest[path] = {"bytes": len(raw), "sha256": digest(raw), "git_mode": mode.decode()}
        shim = scratch / "bin"
        shim.mkdir()
        (shim / "python3").symlink_to(selected)
        changed_env = dict(env, PATH=str(shim) + ":" + env["PATH"])
        argv = ["bats", "--formatter", "tap", "--print-output-on-failure", "--filter", FILTER, SOURCE[0]]
        started = datetime.now(timezone.utc).isoformat()
        tick = time.monotonic()
        process = subprocess.Popen(argv, cwd=source, env=changed_env, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        timeout = False
        try:
            stdout, stderr = process.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            timeout = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
        sources_unchanged = all(digest((source / path).read_bytes()) == value["sha256"]
                                for path, value in manifest.items())
        streams = {}
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            secret = re.search(rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----", raw)
            streams[name] = {"bytes": len(raw), "sha256": digest(raw), "withheld_private_key_material": bool(secret)}
            if not secret:
                (output / (name + ".txt")).write_bytes(raw)
                streams[name]["path"] = name + ".txt"
        record = {
            "schema": "GovernanceCaptureBatsInterpreterDiagnostic/v1",
            "source_commit": HEAD, "source_files": manifest,
            "shared_checkout_written": False,
            "execution_tree": "Four exact files exported from pinned Git objects into a disposable directory; not a full source-tree/admission run.",
            "argv": argv, "cwd": str(source),
            "started_at_utc": started, "finished_at_utc": datetime.now(timezone.utc).isoformat(),
            "duration_seconds": round(time.monotonic() - tick, 3),
            "environment": changed_env, "preflight_sha256": digest(preflight_raw),
            "environment_delta": {"PATH": "Prepended a directory containing only python3 -> /usr/bin/python3; all other baseline variables and PATH entries retained."},
            "selected_python_real_path": str(Path(selected).resolve()),
            "selected_python_sha256": digest(Path(selected).read_bytes()),
            "exit_code": process.returncode, "timed_out": timeout, "streams": streams,
            "exported_source_bytes_unchanged": sources_unchanged,
            "scope": "Only the same three original Bats tests, with their original fixture curl/date commands and disposable synthetic credentials. No real outbound request, source repair, policy override, or full root/native rerun.",
            "first_full_profile_and_exact_environment_results_preserved": True,
        }
        (output / "diagnostic.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"exit_code": process.returncode, "timed_out": timeout,
                      "exported_source_bytes_unchanged": sources_unchanged, "streams": streams}))
    return 0 if sources_unchanged and not timeout else 1


if __name__ == "__main__":
    raise SystemExit(main())
