#!/usr/bin/env python3
"""Measure the pinned native read-only scenario boundary without editing upstream."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
REPOSITORY = ROOT.parents[1]
MANIFEST = ROOT / "cases.json"
PROBE = ROOT / "probe.rs"
BUILD_HELPER = REPOSITORY / "conformance/pr273_candidate/run.py"
NATIVE_HELPER = REPOSITORY / "scripts/run_native_reader.py"
REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
SOURCE_FILES = (
    "Cargo.lock", "Cargo.toml", "rust-toolchain.toml", "crates/cli/Cargo.toml",
    "crates/cli/build.rs", "crates/cli/src/run.rs", "crates/cli/src/effect.rs",
    "crates/cli/src/work_item.rs", "crates/cli/src/workspace.rs", "crates/cli/tests/run_effect.rs",
    "crates/core/src/agent_loop.rs", "crates/core/src/execution.rs", "crates/core/src/permission/contract.rs",
)

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("read_only_build_helpers", BUILD_HELPER)
build_helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_helper)
helper = build_helper.helper
require = helper.require


def source_state(runner, label):
    result = runner.source_state(label)
    branch = runner.command(label + "-branch", ["git", "symbolic-ref", "--short", "HEAD"],
                            runner.args.source_checkout).decode().strip()
    top = runner.command(label + "-root", ["git", "rev-parse", "--show-toplevel"],
                         runner.args.source_checkout).decode().strip()
    require(branch == "main" and Path(top).resolve() == runner.args.source_checkout,
            "SOURCE_CHECKOUT_MISMATCH", label)
    result["branch"] = branch
    return result


def select_artifact(messages, name, kind, build_dir):
    message = helper.artifact(messages, name, kind)
    if kind == "proc-macro":
        candidates = [name for name in message["filenames"] if name.endswith(".so")]
        require(len(candidates) == 1, "PROC_MACRO_ARTIFACT_AMBIGUOUS", "build")
        path = Path(candidates[0]).resolve()
        require(path.is_relative_to(build_dir), "ARTIFACT_OUTSIDE_BUILD", "build")
    else:
        path = helper.artifact_path(message, build_dir, executable=(kind == "test"))
    return message, path


def execute(args, report):
    runner = build_helper.Runner(args, report)
    for name in ("RUSTC_BOOTSTRAP", "ARCANA_GIT_SHA", "ARCANA_GIT_DIRTY"):
        if runner.environment.pop(name, None) is not None:
            runner.removed_overrides.append(name)
    require(not any(name in os.environ for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")),
            "AMBIENT_GIT_CONTEXT_UNSUPPORTED", "source")
    before = source_state(runner, "source_before")
    manifest_raw = helper.read_bounded(MANIFEST)
    manifest = helper.load_json(manifest_raw)
    require(manifest["version"] == 1 and manifest["source_revision"] == REVISION and len(manifest["cases"]) == 11,
            "CORPUS_PIN_OR_SIZE_MISMATCH", "input")
    ids = [case["id"] for case in manifest["cases"]]
    require(len(set(ids)) == 11 and all(re.fullmatch(r"[a-z0-9-]+", name) for name in ids), "CORPUS_ID_INVALID", "input")
    fixtures = {}
    for name in (manifest["seed_file"], manifest["contract_file"]):
        path = (ROOT / name).resolve()
        require(path.is_relative_to(ROOT / "fixtures"), "FIXTURE_PATH_INVALID", "input")
        fixtures[name] = helper.read_bounded(path)
    for case in manifest["cases"]:
        require(helper.sha256(case["final_response"].encode()) == case["expected_final_sha256"],
                "OUTPUT_ORACLE_MISMATCH", "input")
    require(helper.sha256(fixtures[manifest["seed_file"]]) == manifest["seed_sha256"], "SEED_ORACLE_MISMATCH", "input")
    report["inputs"] = {
        "manifest": helper.hash_file(MANIFEST), "manifest_raw_utf8": manifest_raw.decode(),
        "probe": helper.hash_file(PROBE), "runner": helper.hash_file(Path(__file__)),
        "build_helper": helper.hash_file(BUILD_HELPER), "native_helper": helper.hash_file(NATIVE_HELPER),
        "fixtures": {name: {"bytes": len(raw), "sha256": helper.sha256(raw)} for name, raw in fixtures.items()},
        "source_files": {name: helper.hash_file(args.source_checkout / name) for name in SOURCE_FILES},
    }
    report["build_environment"] = {"RUSTC": "<RUSTC>", "CARGO_TARGET_DIR": "<BUILD_DIR>",
                                   "removed_overrides": runner.removed_overrides, "GIT_OPTIONAL_LOCKS": "0"}
    report["toolchain"] = {
        "rustc": runner.command("rustc-version", [args.rustc, "--version", "--verbose"], args.source_checkout).decode().strip(),
        "cargo": runner.command("cargo-version", [args.cargo, "--version", "--verbose"], args.source_checkout).decode().strip(),
    }
    built = runner.command("build-run-effect", [args.cargo, "test", "--locked", "-p", "arcana-agent",
                           "--test", "run_effect", "--no-run", "--message-format=json"],
                           args.source_checkout, timeout=600, retain_stdout=False)
    messages = [helper.load_json(line) for line in built.splitlines() if line.strip()]
    require(any(message.get("reason") == "build-finished" and message.get("success") for message in messages),
            "CARGO_BUILD_NOT_FINISHED", "build")
    selected = {}
    for name, kind in (("arcana_cli", "lib"), ("arcana_core", "lib"), ("serde_json", "lib"), ("sha2", "lib"),
                       ("tokio", "lib"), ("tokio_util", "lib"), ("async_trait", "proc-macro"), ("run_effect", "test")):
        selected[name] = select_artifact(messages, name, kind, args.build_dir)
    require(Path(selected["arcana_cli"][0]["manifest_path"]).resolve() == args.source_checkout / "crates/cli/Cargo.toml",
            "CLI_ARTIFACT_SOURCE_MISMATCH", "build")
    artifact_dirs = {path.parent for _, path in selected.values()}
    require(len(artifact_dirs) == 1, "MIXED_BUILD_ARTIFACTS", "build")
    report["native_build"] = {"artifacts": [{"target": name, "package_id": runner.normalize(message["package_id"]),
                                            "features": message["features"], "profile": message["profile"],
                                            "path": runner.normalize(str(path)), **helper.hash_file(path)}
                                           for name, (message, path) in selected.items()]}
    executable = args.build_dir / "read-only-probe"
    require(not executable.is_symlink(), "PROBE_OUTPUT_SYMLINK", "build")
    compile_command = [args.rustc, "--edition=2021", "-L", "dependency=" + str(next(iter(artifact_dirs)))]
    for name, (_, path) in selected.items():
        if name != "run_effect":
            compile_command += ["--extern", name + "=" + str(path)]
    compile_command += [PROBE, "-o", executable]
    runner.command("compile-read-only-probe", compile_command, REPOSITORY, timeout=180)
    report["probe_binary"] = helper.hash_file(executable)
    with tempfile.TemporaryDirectory(prefix="read-only-native-") as temporary:
        temporary = Path(temporary).resolve()
        runner.replacements = sorted(runner.replacements + [(str(temporary), "<RUNTIME>")],
                                     key=lambda item: -len(item[0]))
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"}
        for kind in ("CONFIG", "DATA", "CACHE", "STATE"):
            directory = temporary / kind.lower()
            directory.mkdir()
            env["XDG_" + kind + "_HOME"] = str(directory)
        runtime_root = temporary / "cases"
        runtime_root.mkdir()
        previous_env = runner.environment
        runner.environment = env
        try:
            native_tests = runner.command("run-upstream-run-effect", [selected["run_effect"][1], "--test-threads=1"],
                                          args.source_checkout, timeout=120).decode()
            counts = build_helper.test_counts(native_tests)
            require(counts["passed"] == 7, "UPSTREAM_TEST_COUNT_MISMATCH", "native-tests")
            report["native_tests"] = {"target": "run_effect", **counts}
            raw = runner.command("run-read-only-probe", [executable, MANIFEST, runtime_root],
                                 REPOSITORY, timeout=120)
        finally:
            runner.environment = previous_env
        report["runtime_environment"] = {"strategy": "constructed PATH/LANG and isolated XDG config/data/cache/state",
                                         "inherited_arcana_variables": False, "model_http_client_instantiated": False,
                                         "model_or_service_credentials": False, "model_endpoint_override": False,
                                         "connector": "authored scripted ModelConnector; actual driver/cascade/tools/audit"}
        observations = [helper.load_json(line[len(b"READ_ONLY_OBSERVATION "):]) for line in raw.splitlines()
                        if line.startswith(b"READ_ONLY_OBSERVATION ")]
        require([case["id"] for case in observations] == ids, "OBSERVATION_IDS_MISMATCH", "native-probe")
        report["cases"] = []
        outputs = ROOT / "outputs"
        require(not outputs.is_symlink(), "OUTPUT_DIRECTORY_SYMLINK", "retention")
        outputs.mkdir(exist_ok=True)
        for case, observed in zip(manifest["cases"], observations):
            require(observed["status"] == "observed" and observed["source_revision"] == REVISION,
                    "NATIVE_OBSERVATION_INVALID", "native-probe")
            output = observed["final_output"]
            if output["present"]:
                relative = f"outputs/{case['id']}.txt"
                require(output["retained_path"] == relative, "OUTPUT_PATH_MISMATCH", "retention")
                captured_path = (runtime_root / relative).resolve()
                require(captured_path.is_relative_to(runtime_root) and not (runtime_root / relative).is_symlink(),
                        "CAPTURE_PATH_INVALID", "retention")
                retained = helper.read_bounded(captured_path)
                require(len(retained) == output["bytes"] and helper.sha256(retained) == output["sha256"]
                        and retained.decode() == output["utf8"], "OUTPUT_CAPTURE_MISMATCH", "retention")
                destination = ROOT / relative
                require(not destination.is_symlink() and destination.resolve().parent == outputs.resolve(),
                        "OUTPUT_DESTINATION_INVALID", "retention")
                destination.write_bytes(retained)
            failures = helper.subset_failures(case["expected_native"], observed)
            if observed["scripted_connector"]["calls"] != observed["driver"]["turns"]:
                failures.append("$.scripted_connector.calls")
            if case["capability_policy"] == "contract-read-grep" and case["tool_call"]["name"] != "read":
                decisions = [entry for entry in observed["audit"]["records"] if entry.get("phase") == "decision"]
                if not (len(decisions) == 1 and decisions[0].get("layer") == "contract-allowlist"
                        and decisions[0].get("decision") == "Denied"):
                    failures.append("$.audit.contract_allowlist_denial")
            observed["expectation_failures"] = failures
            observed["expectations_matched"] = not failures
            report["cases"].append(observed)
    after = source_state(runner, "source_after")
    require(before == after and helper.hash_file(executable) == report["probe_binary"], "SOURCE_OR_PROBE_CHANGED", "verification")
    require(MANIFEST.read_bytes() == manifest_raw and helper.hash_file(PROBE) == report["inputs"]["probe"]
            and helper.hash_file(Path(__file__)) == report["inputs"]["runner"]
            and helper.hash_file(BUILD_HELPER) == report["inputs"]["build_helper"]
            and helper.hash_file(NATIVE_HELPER) == report["inputs"]["native_helper"]
            and all((ROOT / name).read_bytes() == raw for name, raw in fixtures.items())
            and all(helper.hash_file(args.source_checkout / name) == value for name, value in report["inputs"]["source_files"].items())
            and all(helper.hash_file(path) == {"bytes":record["bytes"],"sha256":record["sha256"]}
                    for (_, path), record in zip(selected.values(), report["native_build"]["artifacts"])),
            "INPUT_OR_LIBRARY_CHANGED", "verification")
    report["inputs_and_artifacts_unchanged"] = True
    require(all(case["expectations_matched"] for case in report["cases"]), "OBSERVATION_MISMATCH", "comparison")
    report["summary"] = {"cases": len(report["cases"]), "expectations_matched": len(report["cases"]),
                         "native_upstream_tests_passed": 7, "task_acceptance": "not assessed", "authority": "not supplied or assessed"}
    report["status"] = "passed"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-checkout", "cargo", "rustc", "build-dir", "report"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args(argv)
    for name, value in vars(args).items():
        setattr(args, name, value.resolve())
    if (args.report.parent != ROOT or not re.fullmatch(r"results(?:-[a-z0-9.]+)+\.json", args.report.name)
            or args.report in {args.cargo,args.rustc} or args.report.is_relative_to(args.source_checkout)
            or args.build_dir.is_relative_to(args.source_checkout) or args.build_dir.is_relative_to(REPOSITORY)):
        print(json.dumps({"status":"failed","failure":"OUTPUT_PATH_INVALID"}))
        return 2
    record = {"version":1,"status":"failed","source_revision":REVISION,"commands":[],
              "created_at_utc":datetime.now(timezone.utc).isoformat(),
              "scope":"actual native CLI component with scripted connector; read-only scenario characterization",
              "upstream_source_mutated":False,"authority_grant_supplied":False,"production_service_calls":"not configured"}
    try:
        execute(args,record)
    except helper.Failure as error:
        record["failure"] = {"code":error.code,"phase":error.phase}
    except (OSError,ValueError,KeyError,TypeError):
        record["failure"] = {"code":"HARNESS_INPUT_OR_IO_ERROR"}
    except KeyboardInterrupt:
        record["failure"] = {"code":"INTERRUPTED"}
    record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    args.report.write_text(json.dumps(record,indent=2,sort_keys=True,ensure_ascii=True,allow_nan=False)+"\n")
    print(json.dumps({"status":record["status"],"summary":record.get("summary"),"failure":record.get("failure")}))
    return 0 if record["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
