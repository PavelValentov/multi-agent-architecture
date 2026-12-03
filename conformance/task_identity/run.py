#!/usr/bin/env python3
"""Characterize requested/returned task identity using the actual pinned CLI.

Builds unchanged upstream source and uses only local synthetic HTTP responses.
No task-run grant or production model configuration is supplied. The missing
model-token error is a continuation sentinel, not a measured network counter.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import tempfile
import threading
import time


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "cases.json"
REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
MAX_OUTPUT = 16 * 1024 * 1024
SOURCE_FILES = (
    "Cargo.lock", "Cargo.toml", "rust-toolchain.toml", "crates/cli/Cargo.toml",
    "crates/cli/build.rs", "crates/cli/src/main.rs", "crates/cli/src/work_item.rs",
    "crates/connectors/src/muneral.rs", "crates/connectors/src/model_connector.rs",
    "crates/core/src/contract_authority.rs",
)


class Refusal(Exception):
    pass


def require(condition, code):
    if not condition:
        raise Refusal(code)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_hash(path):
    with path.open("rb") as handle:
        hasher = hashlib.sha256()
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def command(argv, cwd, env, timeout=60):
    """Bound child lifetime and captured output; never invoke a shell."""
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        process = subprocess.Popen(
            list(map(str, argv)), cwd=cwd, env=env, stdin=subprocess.DEVNULL,
            stdout=stdout, stderr=stderr, start_new_session=(os.name == "posix"),
        )
        deadline = time.monotonic() + timeout
        failure = None
        while process.poll() is None:
            if time.monotonic() >= deadline:
                failure = "COMMAND_TIMEOUT"
            if max(os.fstat(stdout.fileno()).st_size,
                   os.fstat(stderr.fileno()).st_size) > MAX_OUTPUT:
                failure = "COMMAND_OUTPUT_LIMIT"
            if failure:
                if os.name == "posix":
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                else:
                    process.kill()
                process.wait(timeout=10)
                break
            try:
                process.wait(timeout=0.1)
            except subprocess.TimeoutExpired:
                pass
        stdout.seek(0)
        stderr.seek(0)
        out, err = stdout.read(MAX_OUTPUT + 1), stderr.read(MAX_OUTPUT + 1)
    require(not failure, failure)
    require(max(len(out), len(err)) <= MAX_OUTPUT, "COMMAND_OUTPUT_LIMIT")
    return process.returncode, out, err


def source_state(source):
    def git(*args):
        code, out, _err = command(["git", *args], source, os.environ)
        require(code == 0, "SOURCE_GIT_UNAVAILABLE")
        return out.decode().strip()
    result = {
        "head": git("rev-parse", "HEAD"),
        "tree": git("rev-parse", "HEAD^{tree}"),
        "tracked_clean": not git("status", "--porcelain", "--untracked-files=no"),
    }
    require(result["head"] == REVISION, "SOURCE_REVISION_MISMATCH")
    require(result["tracked_clean"], "SOURCE_TRACKED_CHANGES")
    return result


def normalize(text, replacements):
    for original, replacement in sorted(replacements.items(), key=lambda pair: -len(pair[0])):
        text = text.replace(original, replacement)
    return text


def captured(raw, replacements):
    return {
        "raw_bytes": len(raw), "raw_sha256": sha(raw),
        "text": normalize(raw.decode("utf-8", errors="replace"), replacements),
        "text_paths_normalized": True,
        "hash_scope": "original process bytes before path normalization",
    }


def tree_files(root):
    files = {}
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), "UNEXPECTED_WORKSPACE_SYMLINK")
        if path.is_file():
            files[str(path.relative_to(root))] = file_hash(path)
    return files


def fixture_path(name):
    path = (ROOT / name).resolve()
    require(path.is_relative_to(ROOT / "fixtures") and path.is_file(), "FIXTURE_PATH_INVALID")
    require(path.stat().st_size <= 4096, "FIXTURE_TOO_LARGE")
    return path


def run_case(case, manifest, payloads, binary):
    task_path = "/api/v1/tasks/" + manifest["requested_task"]
    readiness_path = task_path + "/readiness"
    task_body = payloads[case["task_body"]]
    readiness_body = payloads[manifest["readiness"]]
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def respond(self):
            if self.command == "GET" and self.path == task_path:
                status, body = case["task_status"], task_body
            elif self.command == "GET" and self.path == readiness_path:
                status, body = 200, readiness_body
            else:
                status, body = 404, b'{"error":"unexpected synthetic route"}\n'
            requests.append({"method": self.command, "path": self.path,
                             "response_status": status, "response_body_sha256": sha(body)})
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        do_GET = respond
        do_POST = respond
        do_PUT = respond
        do_PATCH = respond
        do_DELETE = respond

        def log_message(self, _format, *args):
            pass

    with tempfile.TemporaryDirectory(prefix="task-identity-") as temporary:
        temporary = Path(temporary).resolve()
        work, inputs = temporary / "work", temporary / "inputs"
        work.mkdir()
        inputs.mkdir()
        (work / "sentinel.txt").write_text("Synthetic protected source: unchanged.\n")
        contract = inputs / "contract.json"
        contract.write_bytes(payloads[manifest["contract"]])
        key = inputs / "muneral.key"
        key.write_text("mun_sk_synthetic_identity_fixture_only\n")
        key.chmod(0o600)
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"}
        for kind in ("CONFIG", "DATA", "CACHE", "STATE"):
            directory = temporary / kind.lower()
            directory.mkdir()
            env["XDG_" + kind + "_HOME"] = str(directory)
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        env.update(ARCANA_MUNERAL_URL=f"http://127.0.0.1:{server.server_port}/api/v1",
                   ARCANA_MUNERAL_KEY_FILE=str(key))
        before = tree_files(work)
        contract_before = file_hash(contract)
        argv = [binary, "run", "--cwd", work, "--work-item", manifest["requested_task"],
                "--contract-file", contract]
        try:
            code, out, err = command(argv, work, env, timeout=40)
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()
        after = tree_files(work)
        replacements = {str(temporary): "<CASE_DIR>", str(binary): "<ARCANA_BINARY>"}
        markers = [json.loads(line[len("ARCANA_RUN_DONE "):])
                   for line in out.decode().splitlines() if line.startswith("ARCANA_RUN_DONE ")]
        require(len(markers) == 1, "CLI_MARKER_MISSING_OR_AMBIGUOUS")
        marker = markers[0]
        received = json.loads(task_body).get("id")
        expected_paths = [task_path] + [readiness_path] * case["expected_readiness_requests"]
        checks = {
            "refusal_exit": code == 1,
            "refusal_code": marker.get("code") == case["expected_code"],
            "not_completed": marker.get("completed") is False,
            "requested_routes": [r["path"] for r in requests] == expected_paths,
            "get_only": all(r["method"] == "GET" for r in requests),
            "fixture_identity": received == case["expected_returned_task"],
            "work_files_unchanged": before == after,
            "contract_input_unchanged": file_hash(contract) == contract_before,
            "no_receipt": not (work / "receipts").exists(),
            "model_constructor_sentinel_absent": b"ARCANA_MC_TOKEN" not in err,
        }
        return {
            "id": case["id"], "requested_task": manifest["requested_task"],
            "returned_task": received,
            "task_identity_matches": received == manifest["requested_task"] if received else None,
            "argv": [normalize(str(arg), replacements) for arg in argv],
            "exit_code": code, "stdout": captured(out, replacements),
            "stderr": captured(err, replacements), "marker": marker,
            "request_log": requests,
            "work_files_before": before, "work_files_after": after,
            "checks": checks, "expectations_matched": all(checks.values()),
            "model_network_call_count": None,
            "model_observation_limit": "missing-token continuation sentinel and source control-flow; no measured model endpoint counter",
        }


def run(args, record):
    record["source_before"] = source_state(args.source_checkout)
    raw_manifest = MANIFEST.read_bytes()
    manifest = json.loads(raw_manifest)
    require(manifest["version"] == 1 and manifest["source_revision"] == REVISION, "MANIFEST_PIN_MISMATCH")
    require(len(manifest["cases"]) == 3, "CORPUS_SIZE_MISMATCH")
    require(re.fullmatch(r"[a-z0-9-]+", manifest["requested_task"]), "TASK_NAME_INVALID")
    names = {manifest["contract"], manifest["readiness"]}
    names.update(case["task_body"] for case in manifest["cases"])
    payloads = {name: fixture_path(name).read_bytes() for name in sorted(names)}
    # The negative is paired: returned id is the only task-row field changed.
    paired = json.loads(payloads["fixtures/task-matching.json"])
    paired["id"] = "synthetic-task-b"
    require(paired == json.loads(payloads["fixtures/task-foreign.json"]), "UNPAIRED_TASK_FIXTURE")
    script_hash = file_hash(Path(__file__))
    record["inputs"] = {
        "manifest_sha256": sha(raw_manifest), "runner_sha256": script_hash,
        "responses": {name: {"raw_utf8": raw.decode(), "bytes": len(raw), "sha256": sha(raw)}
                      for name, raw in payloads.items()},
        "source_files": {name: file_hash(args.source_checkout / name) for name in SOURCE_FILES},
    }
    args.build_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    removed = [name for name in ("RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "RUSTC_WRAPPER", "RUSTC_WORKSPACE_WRAPPER",
                                "RUSTC_BOOTSTRAP", "ARCANA_GIT_SHA")
               if env.pop(name, None) is not None]
    env.update(RUSTC=str(args.rustc), CARGO_TARGET_DIR=str(args.build_dir), CARGO_TERM_COLOR="never")
    replacements = {str(args.source_checkout): "<SOURCE_CHECKOUT>", str(args.build_dir): "<BUILD_DIR>",
                    str(args.cargo): "<CARGO>", str(args.rustc): "<RUSTC>",
                    str(Path(env.get("CARGO_HOME", Path.home() / ".cargo")).resolve()): "<CARGO_HOME>",
                    str(ROOT.parents[1]): "<ARCHITECTURE_CHECKOUT>",
                    str(ROOT.parents[2]): "<WORKSPACE>"}
    record["build_environment"] = {"removed_overrides": removed, "RUSTC": "<RUSTC>", "CARGO_TARGET_DIR": "<BUILD_DIR>"}
    record["commands"] = []
    for label, argv in (
        ("rustc-version", [args.rustc, "--version", "--verbose"]),
        ("cargo-version", [args.cargo, "--version", "--verbose"]),
        ("build-cli", [args.cargo, "build", "--locked", "-p", "arcana-agent", "--bin", "arcana", "--message-format=json"]),
    ):
        code, out, err = command(argv, args.source_checkout, env, timeout=600 if label == "build-cli" else 30)
        observation = {"label": label, "argv": [normalize(str(a), replacements) for a in argv],
                       "exit_code": code, "stderr": captured(err, replacements)}
        if label != "build-cli":
            observation["stdout"] = captured(out, replacements)
        else:
            observation["stdout"] = {"raw_bytes": len(out), "raw_sha256": sha(out), "retained": "selected Cargo artifacts below"}
            diagnostics = []
            for line in out.splitlines():
                try:
                    message = json.loads(line)
                except ValueError:
                    continue
                if message.get("reason") == "compiler-message" and message.get("message", {}).get("level") == "error":
                    diagnostic = message["message"]
                    diagnostics.append({"package_id": normalize(message["package_id"], replacements),
                                        "code": (diagnostic.get("code") or {}).get("code"),
                                        "message": diagnostic["message"],
                                        "rendered": normalize(diagnostic.get("rendered") or "", replacements)})
            observation["compiler_errors"] = diagnostics
        record["commands"].append(observation)
        require(code == 0, "BUILD_OR_VERSION_COMMAND_FAILED")
    messages = [json.loads(line) for line in out.splitlines() if line.strip()]
    require(any(m.get("reason") == "build-finished" and m.get("success") for m in messages), "BUILD_NOT_FINISHED")
    artifacts = [m for m in messages if m.get("reason") == "compiler-artifact"
                 and m["target"]["name"] == "arcana" and "bin" in m["target"]["kind"]]
    require(len(artifacts) == 1 and artifacts[0].get("executable"), "BINARY_ARTIFACT_AMBIGUOUS")
    artifact = artifacts[0]
    binary = Path(artifact["executable"]).resolve()
    require(binary.is_relative_to(args.build_dir), "BINARY_OUTSIDE_BUILD")
    require(Path(artifact["manifest_path"]).resolve() == args.source_checkout / "crates/cli/Cargo.toml", "BINARY_SOURCE_MISMATCH")
    binary_hash = file_hash(binary)
    code, version, error = command([binary, "version"], args.source_checkout, env)
    require(code == 0 and f"({REVISION[:7]})" in version.decode() and b"WARNING" not in version, "BINARY_REVISION_MISMATCH")
    record["binary"] = {"sha256": binary_hash, "bytes": binary.stat().st_size,
                        "package_id": normalize(artifact["package_id"], replacements),
                        "features": artifact["features"], "profile": artifact["profile"],
                        "version": version.decode().strip(), "version_stderr": captured(error, replacements)}
    record["runtime_environment"] = {
        "strategy": "constructed environment: PATH, LANG, isolated XDG CONFIG/DATA/CACHE/STATE, loopback Muneral URL, synthetic key-file path",
        "inherited_arcana_variables": False, "model_token_present": False,
        "production_model_url_override": False, "http_proxy_variables_present": False,
    }
    record["cases"] = []
    for case in manifest["cases"]:
        record["cases"].append(run_case(case, manifest, payloads, binary))
    record["source_after"] = source_state(args.source_checkout)
    unchanged = (record["source_before"] == record["source_after"]
                 and file_hash(binary) == binary_hash and file_hash(Path(__file__)) == script_hash
                 and MANIFEST.read_bytes() == raw_manifest
                 and all(fixture_path(name).read_bytes() == raw for name, raw in payloads.items())
                 and all(file_hash(args.source_checkout / name) == value for name, value in record["inputs"]["source_files"].items()))
    record["inputs_and_binary_unchanged"] = unchanged
    require(unchanged, "INPUT_CHANGED_DURING_RUN")
    require(all(case["expectations_matched"] for case in record["cases"]), "OBSERVATION_MISMATCH")
    record["summary"] = {"cases": len(record["cases"]), "expectations_matched": len(record["cases"]),
                         "foreign_identity_reached_authority": record["cases"][1]["marker"]["code"] == "CONTRACT_AUTHORITY_UNAVAILABLE",
                         "accepted_tasks": 0}
    record["status"] = "passed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-checkout", "cargo", "rustc", "build-dir", "report"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args(argv)
    for name, value in vars(args).items():
        setattr(args, name, value.resolve())
    protected = {MANIFEST.resolve(), Path(__file__).resolve(), args.cargo, args.rustc}
    report_name_allowed = re.fullmatch(r"(?:results|build-failure)(?:-[a-z0-9.]+)+\.json", args.report.name)
    if (args.report.parent != ROOT or not report_name_allowed or args.report in protected
            or args.report.is_relative_to(ROOT / "fixtures")
            or args.report.is_relative_to(args.source_checkout)
            or args.build_dir.is_relative_to(args.source_checkout)
            or args.build_dir.is_relative_to(ROOT.parents[1])):
        print(json.dumps({"status": "failed", "code": "OUTPUT_PATH_INVALID"}))
        return 2
    record = {"version": 1, "status": "failed", "source_revision": REVISION,
              "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "actual CLI with synthetic loopback task responses; task identity characterization",
              "authority_grant_supplied": False, "production_service_calls": "not configured",
              "model_call_counter": "not measured", "effects": "temporary fixture, state and work directories only"}
    try:
        run(args, record)
    except Refusal as error:
        record["failure"] = str(error)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        record["failure"] = "HARNESS_INPUT_OR_IO_ERROR"
    if "source_after" not in record:
        try:
            record["source_after"] = source_state(args.source_checkout)
        except (Refusal, OSError, ValueError, subprocess.SubprocessError):
            record["source_after_verification"] = "failed"
    record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(record, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n")
    print(json.dumps({"status": record["status"], "summary": record.get("summary"), "failure": record.get("failure")}))
    return 0 if record["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
