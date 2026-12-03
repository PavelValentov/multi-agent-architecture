#!/usr/bin/env python3
"""Review one pinned candidate in the existing canonical upstream checkout.

This temporarily changes the upstream index and working files while leaving its
main branch and HEAD at the recorded baseline. The caller must first establish
exclusive ownership of that checkout. No branch, worktree, merge or remote write
is created. Unexpected source changes prevent automatic restoration.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import signal
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parents[2]
OWNED = Path(__file__).resolve().parent
BASELINE = "6df7a605e608c68e031e5d11323b29e70058c4bf"
CANDIDATE = "00778eb61f896c4c93b0636eb34f3998e5a599d3"
MERGE_BASE = "ed52641bf7979bab48a6468350b147234f55f2f9"
HELPER = ROOT / "scripts/run_native_reader.py"
BASELINE_REPORT = ROOT / "docs/progress/native-reader-results-2026-12-03.json"
BASELINE_REPORT_SHA256 = "1ad82c7edf34faf533e7980cb3adeaa64a55d0176bd8387a5797119692aa7626"
CORE_TESTS = (
    "contract_binding", "contract_bignum_routes", "contract_profile_route",
    "contract_strict_binding", "contract_strict_canonical_fixtures",
    "contract_strict_parity", "contract_strict_pin", "contract_strict_profile",
)
CLI_TESTS = ("run_work_item_profile_route", "run_work_item_refusal_evidence")
TABLE_NAMES = ("kc2_canonical_fixture_table.json", "kc2_tools_parity_table.json")

spec = importlib.util.spec_from_file_location("native_reader_review_helpers", HELPER)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class Runner(helper.Runner):
    """Keep compiler children terminated before the source restoration runs."""

    @staticmethod
    def stop(process):
        if os.name == "posix":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            process.kill()
        process.wait(timeout=10)

    def command(self, label, arguments, cwd, raw_input=b"", timeout=60,
                retain_stdout=True):
        arguments = [str(value) for value in arguments]
        record = {"label": label,
                  "argv": [self.normalize(value) for value in arguments],
                  "cwd": self.normalize(str(cwd)), "timeout_seconds": timeout}
        self.report["commands"].append(record)
        with tempfile.TemporaryFile() as stdin, tempfile.TemporaryFile() as stdout, \
                tempfile.TemporaryFile() as stderr:
            stdin.write(raw_input)
            stdin.seek(0)
            process = subprocess.Popen(
                arguments, cwd=cwd, env=self.environment,
                stdin=stdin, stdout=stdout, stderr=stderr,
                start_new_session=(os.name == "posix"),
            )
            deadline = time.monotonic() + timeout
            failure = None
            try:
                while process.poll() is None:
                    if time.monotonic() >= deadline:
                        failure = "COMMAND_TIMEOUT"
                    if max(os.fstat(stdout.fileno()).st_size,
                           os.fstat(stderr.fileno()).st_size) > helper.MAX_STREAM_BYTES:
                        failure = "COMMAND_OUTPUT_LIMIT"
                    if failure:
                        self.stop(process)
                        break
                    try:
                        process.wait(timeout=0.1)
                    except subprocess.TimeoutExpired:
                        pass
            except BaseException:
                # The finally block restores tracked source. No still-running
                # compiler or test may continue reading it across that change.
                self.stop(process)
                record.update(exit_code=process.returncode, interrupted=True)
                raise
            stdout.seek(0)
            stderr.seek(0)
            out = stdout.read(helper.MAX_STREAM_BYTES + 1)
            err = stderr.read(helper.MAX_STREAM_BYTES + 1)
        record["exit_code"] = process.returncode
        record["stdout"] = {
            "bytes": len(out), "sha256": helper.sha256(out),
            "sha256_scope": "captured-original-process-bytes",
            "retained": retain_stdout and len(out) <= helper.MAX_STREAM_BYTES,
        }
        if retain_stdout and len(out) <= helper.MAX_STREAM_BYTES:
            normalized = self.normalize(out.decode("utf-8", errors="replace"))
            record["stdout"].update(text=normalized, text_paths_normalized=True,
                                    normalized_text_sha256=helper.sha256(normalized.encode()))
        normalized_error = self.normalize(err[:helper.MAX_STREAM_BYTES].decode("utf-8", errors="replace"))
        record["stderr"] = {
            "bytes": len(err), "sha256": helper.sha256(err),
            "sha256_scope": "captured-original-process-bytes", "text": normalized_error,
            "text_paths_normalized": True,
            "normalized_text_sha256": helper.sha256(normalized_error.encode()),
        }
        helper.require(not failure and max(len(out), len(err)) <= helper.MAX_STREAM_BYTES,
                       failure or "COMMAND_OUTPUT_LIMIT", label)
        helper.require(process.returncode == 0, "COMMAND_FAILED", label)
        return out


def git(runner, label, *arguments):
    return runner.command(label, ["git", *arguments], runner.args.source_checkout)


def state(runner, label):
    result = {
        "head": git(runner, label + "-head", "rev-parse", "HEAD").decode().strip(),
        "branch": git(runner, label + "-branch", "symbolic-ref", "--short", "HEAD").decode().strip(),
        "index_tree": git(runner, label + "-index", "write-tree").decode().strip(),
        "worktree_diff": git(runner, label + "-worktree", "diff", "--no-ext-diff", "--name-only").decode().splitlines(),
        "untracked": git(runner, label + "-untracked", "ls-files", "--others", "--exclude-standard").decode().splitlines(),
    }
    runner.report[label] = result
    return result


def source_matches(observed, tree):
    return (observed["head"] == BASELINE and observed["branch"] == "main"
            and observed["index_tree"] == tree and not observed["worktree_diff"]
            and not observed["untracked"])


def test_counts(output):
    match = re.search(
        r"test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out",
        output,
    )
    helper.require(match is not None, "TEST_SUMMARY_MISSING", "native-tests")
    counts = dict(zip(("passed", "failed", "ignored", "measured", "filtered_out"),
                      map(int, match.groups())))
    helper.require(counts["passed"] > 0 and counts["failed"] == counts["ignored"]
                   == counts["measured"] == counts["filtered_out"] == 0,
                   "TEST_SUMMARY_UNEXPECTED", "native-tests")
    return counts


def build_and_test(runner, package, targets):
    arguments = [runner.args.cargo, "test", "--locked", "-p", package]
    for target in targets:
        arguments += ["--test", target]
    arguments += ["--no-run", "--message-format=json"]
    raw = runner.command("build-" + package, arguments, runner.args.source_checkout,
                         timeout=900, retain_stdout=False)
    messages = [helper.load_json(line) for line in raw.splitlines() if line.strip()]
    helper.require(any(message.get("reason") == "build-finished"
                       and message.get("success") for message in messages),
                   "CARGO_BUILD_NOT_FINISHED", "build")
    runner.report.setdefault("build_provenance_stamps", []).extend({
        "package_id": runner.normalize(message["package_id"]),
        "environment": {name: value for name, value in message.get("env", [])
                        if name in ("ARCANA_GIT_SHA", "ARCANA_GIT_DIRTY")},
    } for message in messages if message.get("reason") == "build-script-executed"
      and any(name in ("ARCANA_GIT_SHA", "ARCANA_GIT_DIRTY")
              for name, _ in message.get("env", [])))
    results = []
    for name in targets:
        message = helper.artifact(messages, name, "test")
        executable = helper.artifact_path(message, runner.args.build_dir, executable=True)
        output = runner.command("test-" + name, [executable, "--test-threads=1"],
                                runner.args.source_checkout, timeout=120).decode()
        results.append({"target": name, "package_id": runner.normalize(message["package_id"]),
                        "features": message["features"], "artifact": runner.normalize(str(executable)),
                        **helper.hash_file(executable), **test_counts(output)})
    return messages, results


def snapshot_inputs(source, fixtures):
    paths = {
        "harness": Path(__file__).resolve(), "shared_runner": HELPER,
        "original_probe": helper.PROBE, "baseline_manifest": helper.MANIFEST,
        "baseline_report": BASELINE_REPORT,
        "candidate/Cargo.lock": source / "Cargo.lock",
        "candidate/Cargo.toml": source / "Cargo.toml",
        "candidate/rust-toolchain.toml": source / "rust-toolchain.toml",
        "candidate/crates/core/Cargo.toml": source / "crates/core/Cargo.toml",
        "candidate/crates/core/src/contract.rs": source / "crates/core/src/contract.rs",
        "candidate/crates/core/src/contract/strict.rs": source / "crates/core/src/contract/strict.rs",
        "candidate/crates/core/src/contract/pin.rs": source / "crates/core/src/contract/pin.rs",
        "candidate/crates/cli/Cargo.toml": source / "crates/cli/Cargo.toml",
        "candidate/crates/cli/build.rs": source / "crates/cli/build.rs",
        "candidate/crates/cli/src/work_item.rs": source / "crates/cli/src/work_item.rs",
    }
    for path in sorted((source / "crates/core/src/contract/schema").glob("*.json")):
        paths["candidate/" + str(path.relative_to(source))] = path
    for family in ("kc2_tools_canonical", "kc2_tools_parity", "kc2_tools_producer"):
        for path in sorted((source / "crates/core/tests/fixtures" / family).glob("*")):
            if path.is_file():
                paths["candidate/" + str(path.relative_to(source))] = path
    for name in CORE_TESTS:
        path = source / "crates/core/tests" / (name + ".rs")
        paths["candidate/" + str(path.relative_to(source))] = path
    for name in CLI_TESTS:
        path = source / "crates/cli/tests" / (name + ".rs")
        paths["candidate/" + str(path.relative_to(source))] = path
    for _, path, _ in fixtures:
        paths[str(path.relative_to(ROOT))] = path
    return {name: helper.hash_file(path) for name, path in sorted(paths.items())}


def corpus_evidence(runner):
    source = runner.args.source_checkout / "crates/core/tests/fixtures"
    canonical = helper.load_json(helper.read_bounded(source / "kc2_tools_canonical/index.json"))
    corpus = helper.load_json(helper.read_bounded(source / "kc2_tools_parity/corpus.json"))
    producer = helper.load_json(helper.read_bounded(source / "kc2_tools_parity/producer_at_pin.json"))
    positives = helper.load_json(helper.read_bounded(source / "kc2_tools_producer/producer_positives.json"))
    helper.require(len(canonical) == 29 and len(corpus["cases"]) == len(producer) == 120
                   and len(positives["cases"]) == 15,
                   "PINNED_CORPUS_COUNTS_CHANGED", "corpus")
    tables = {}
    for name in TABLE_NAMES:
        path = runner.args.build_dir / "tmp" / name
        raw = helper.read_bounded(path)
        tables[name] = {"sha256": helper.sha256(raw), "bytes": len(raw),
                        "observations": helper.load_json(raw)}
    canonical_table = tables[TABLE_NAMES[0]]["observations"]
    parity_table = tables[TABLE_NAMES[1]]["observations"]
    excluded = [name for name, row in canonical_table.items() if row["aras"] == "N/A"]
    capability = [name for name, row in canonical_table.items()
                  if row.get("index") == "ACCEPT" and row["aras"] == "CONTRACT_READER_UNSUPPORTED"]
    differences = [name for name, row in parity_table.items() if row.get("same") is False]
    helper.require(len(excluded) == 4 and len(capability) == 7 and len(differences) == 4,
                   "DECLARED_COVERAGE_CHANGED", "corpus")
    return {
        "canonical_index_cases": len(canonical), "canonical_outside_halves": excluded,
        "canonical_supported_result_counts": dict(Counter(row["aras"] for row in canonical_table.values())),
        "producer_accepted_integers_outside_native_domain": capability,
        "parity_corpus_cases": len(corpus["cases"]),
        "parity_table_cases": len(parity_table),
        "parity_compared_cases": sum("same" in row for row in parity_table.values()),
        "parity_declared_differences": differences,
        "parity_pin_cases_separate": [case["id"] for case in corpus["cases"] if "pin" in case],
        "parity_producer_na": [name for name, row in parity_table.items() if row["producer"] == "N/A"],
        "producer_positive_records": len(positives["cases"]),
        "producer_execution_in_this_run": "not_run; compared with checked-in synthetic observations",
        "tables": tables,
    }


def baseline_differential(runner, messages, fixtures):
    core = helper.artifact(messages, "arcana_core", "lib")
    serde_json = helper.artifact(messages, "serde_json", "lib")
    core_path = helper.artifact_path(core, runner.args.build_dir)
    json_path = helper.artifact_path(serde_json, runner.args.build_dir)
    helper.require(core_path.parent == json_path.parent, "MIXED_BUILD_ARTIFACTS", "probe")
    runner.report["probe_libraries"] = [{
        "target": message["target"]["name"], "features": message["features"],
        "package_id": runner.normalize(message["package_id"]),
        "artifact": runner.normalize(str(path)), **helper.hash_file(path),
    } for message, path in ((core, core_path), (serde_json, json_path))]
    original = helper.read_bounded(helper.PROBE)
    old = ('const READER_REVISION: &str = "' + BASELINE + '";').encode()
    new = ('const READER_REVISION: &str = "' + CANDIDATE + '";').encode()
    helper.require(original.count(old) == 1, "PROBE_REVISION_LABEL_CHANGED", "probe")
    generated = original.replace(old, new)
    probe_source = runner.args.build_dir / "candidate-reader-probe.rs"
    probe_source.write_bytes(generated)
    executable = runner.args.build_dir / "candidate-reader-probe"
    runner.command("compile-candidate-probe", [
        runner.args.rustc, "--edition=2021", "-L", "dependency=" + str(core_path.parent),
        "--extern", "arcana_core=" + str(core_path),
        "--extern", "serde_json=" + str(json_path), probe_source, "-o", executable,
    ], ROOT, timeout=120)
    runner.report["probe"] = {
        "original_source_sha256": helper.sha256(original),
        "generated_source_sha256": helper.sha256(generated),
        "source_change": "only READER_REVISION label: baseline commit to candidate commit",
        "binary": helper.hash_file(executable),
        "entrypoint": "ContractDocument raw deserialization followed by verify (legacy-compatible entrypoint)",
    }
    baseline_raw = helper.read_bounded(BASELINE_REPORT)
    helper.require(helper.sha256(baseline_raw) == BASELINE_REPORT_SHA256,
                   "BASELINE_REPORT_IDENTITY_MISMATCH", "comparison")
    baseline = helper.load_json(baseline_raw)
    helper.require(baseline["status"] == "passed" and baseline["reader_revision"] == BASELINE,
                   "BASELINE_REPORT_INVALID", "comparison")
    by_id = {case["id"]: case for case in baseline["cases"]}
    fields = ("deserialization", "verification", "preimage", "allowlist_source",
              "effective_allowlist", "projection", "source_digest_match")
    results = []
    for case, path, raw in fixtures:
        prior = by_id[case["id"]]
        helper.require(prior["raw_input_sha256"] == helper.sha256(raw)
                       and prior["expected_digest"] == case["expected_digest"],
                       "BASELINE_INPUT_MISMATCH", "comparison")
        output = runner.command("probe-" + case["id"], [
            executable, "--expected-digest", case["expected_digest"], "--emit-synthetic-values",
        ], ROOT, raw_input=raw, timeout=10)
        observed = helper.load_json(output)
        helper.require(observed["status"] == "observed" and observed["reader_revision"] == CANDIDATE,
                       "CANDIDATE_PROBE_NOT_OBSERVED", "comparison")
        helper.verify_probe_hashes(raw, observed)
        differences = [field for field in fields
                       if (prior["native"][field]["status"] != observed[field]["status"]
                           if field == "deserialization"
                           else prior["native"].get(field) != observed.get(field))]
        results.append({
            "id": case["id"], "path": str(path.relative_to(ROOT)),
            "raw_input_sha256": helper.sha256(raw), "raw_input_bytes": len(raw),
            "expected_digest": case["expected_digest"],
            "baseline": {field: prior["native"].get(field) for field in fields},
            "candidate": observed, "differing_fields": differences,
            "candidate_stdout_raw": output.decode(), "candidate_stdout_sha256": helper.sha256(output),
        })
    return {
        "cases": results,
        "summary": {
            "cases": len(results), "unchanged": sum(not row["differing_fields"] for row in results),
            "changed": sum(bool(row["differing_fields"]) for row in results),
            "native_verified": sum(row["candidate"]["verification"]["status"] == "verified" for row in results),
            "native_verification_refused": sum(row["candidate"]["verification"]["status"] == "refused" for row in results),
            "native_deserialization_refused": sum(row["candidate"]["deserialization"]["status"] == "refused" for row in results),
        },
        "interpretation": "Measured legacy-entrypoint differences, not strict-mode or universal parity acceptance",
    }


def execute(args, report):
    runner = Runner(args, report)
    for name in ("RUSTC_BOOTSTRAP", "ARCANA_GIT_SHA", "ARCANA_GIT_DIRTY", "KCLIVE11_EVIDENCE_DIR"):
        if runner.environment.pop(name, None) is not None:
            runner.removed_overrides.append(name)
    before = state(runner, "source_before")
    base_tree = git(runner, "baseline-tree", "rev-parse", BASELINE + "^{tree}").decode().strip()
    candidate_tree = git(runner, "candidate-tree", "rev-parse", CANDIDATE + "^{tree}").decode().strip()
    helper.require(source_matches(before, base_tree), "SOURCE_BASELINE_NOT_CLEAN", "source")
    merge_base = git(runner, "merge-base", "merge-base", BASELINE, CANDIDATE).decode().strip()
    divergence = [int(x) for x in git(runner, "divergence", "rev-list", "--left-right", "--count",
                                     BASELINE + "..." + CANDIDATE).decode().split()]
    helper.require(merge_base == MERGE_BASE and divergence == [8, 17],
                   "CANDIDATE_ANCESTRY_CHANGED", "source")
    report["source_identity"] = {"baseline": BASELINE, "candidate": CANDIDATE,
                                 "baseline_tree": base_tree, "candidate_tree": candidate_tree,
                                 "merge_base": merge_base, "candidate_behind": 8, "candidate_ahead": 17}
    report["toolchain"] = {
        "rustc": runner.command("rustc-version", [args.rustc, "--version", "--verbose"], ROOT).decode().strip(),
        "cargo": runner.command("cargo-version", [args.cargo, "--version", "--verbose"], ROOT).decode().strip(),
        "python": platform.python_version(),
    }
    report["build_environment"] = {"RUSTC": "<RUSTC>", "CARGO_TARGET_DIR": "<BUILD_DIR>",
                                    "ambient_overrides_removed": runner.removed_overrides}
    manifest, fixtures, manifest_hash = helper.load_corpus()
    helper.require(len(fixtures) == 40, "BASELINE_CORPUS_CHANGED", "corpus")
    args.build_dir.mkdir(parents=True, exist_ok=True)
    attempted = False
    completed = False
    try:
        attempted = True
        report["baseline_restored"] = False
        git(runner, "materialize-candidate", "restore", "--source=" + CANDIDATE,
            "--staged", "--worktree", "--", ".")
        candidate_state = state(runner, "source_candidate")
        helper.require(source_matches(candidate_state, candidate_tree),
                       "CANDIDATE_TREE_NOT_EXACT", "source")
        hashes = snapshot_inputs(args.source_checkout, fixtures)
        helper.require(hashes["baseline_manifest"] == manifest_hash, "MANIFEST_READ_HASH_MISMATCH", "input")
        for _, path, raw in fixtures:
            helper.require(hashes[str(path.relative_to(ROOT))] ==
                           {"bytes": len(raw), "sha256": helper.sha256(raw)},
                           "FIXTURE_READ_HASH_MISMATCH", "input")
        report["input_hashes"] = hashes
        for name in TABLE_NAMES:
            (args.build_dir / "tmp" / name).unlink(missing_ok=True)
        messages, report["core_tests"] = build_and_test(runner, "arcana-core", CORE_TESTS)
        report["fixture_evidence"] = corpus_evidence(runner)
        report["baseline_differential"] = baseline_differential(runner, messages, fixtures)
        if args.include_cli_tests:
            _, report["cli_tests"] = build_and_test(runner, "arcana-agent", CLI_TESTS)
        after_hashes = snapshot_inputs(args.source_checkout, fixtures)
        report["inputs_unchanged"] = hashes == after_hashes
        helper.require(report["inputs_unchanged"], "INPUT_CHANGED_DURING_RUN", "source")
        completed = True
    finally:
        if attempted:
            try:
                before_restore = state(runner, "source_before_restore")
                if source_matches(before_restore, candidate_tree):
                    git(runner, "restore-baseline", "restore", "--source=" + BASELINE,
                        "--staged", "--worktree", "--", ".")
                    restored = state(runner, "source_restored")
                    report["baseline_restored"] = source_matches(restored, base_tree)
                    helper.require(report["baseline_restored"], "BASELINE_RESTORE_NOT_EXACT", "restoration")
                elif source_matches(before_restore, base_tree):
                    report["baseline_restored"] = True
                else:
                    report["baseline_restored"] = False
                    report["restoration_refused"] = "Source differs from both expected snapshots; preserved for inspection"
                    raise helper.Failure("CONCURRENT_SOURCE_CHANGE", "restoration")
            except helper.Failure:
                raise
    helper.require(completed and report.get("baseline_restored"), "RUN_NOT_COMPLETE", "final-check")
    report["status"] = "passed"


def main(argv=None):
    parser = helper.ArgumentParser(description=__doc__)
    for name in ("source-checkout", "build-dir", "cargo", "rustc", "report"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--exclusive-source", action="store_true",
                        help="Assert the caller has coordinated exclusive checkout ownership for this run")
    parser.add_argument("--include-cli-tests", action="store_true")
    try:
        args = parser.parse_args(argv)
        for name, value in vars(args).items():
            if isinstance(value, Path):
                setattr(args, name, value.resolve())
        helper.require(args.exclusive_source, "EXCLUSIVE_HANDOFF_REQUIRED", "invocation")
        helper.require(args.report.parent == OWNED
                       and re.fullmatch(r"results-[A-Za-z0-9][A-Za-z0-9_.-]*\.json", args.report.name)
                       and not args.report.is_relative_to(args.source_checkout),
                       "REPORT_PATH_INVALID", "invocation")
        helper.require(not args.build_dir.is_relative_to(args.source_checkout)
                       and not args.source_checkout.is_relative_to(args.build_dir)
                       and not args.build_dir.is_relative_to(ROOT)
                       and not ROOT.is_relative_to(args.build_dir),
                       "BUILD_PATH_INVALID", "invocation")
    except (helper.Failure, OSError, RuntimeError, ValueError) as error:
        print(json.dumps({"status": "failed", "failure": getattr(error, "code", "INVOCATION_ERROR")}))
        return 2
    report = {
        "version": 1, "status": "failed", "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "unmerged-candidate-native-component-review", "commands": [],
        "exclusive_source": "caller-coordinated; unrelated writers are not fenced by this harness",
        "remote_mutations": False, "merge_approval": "not_granted_by_this_run",
        "producer_execution": "not_run", "live_source_e2e": "not_measured",
        "task_authority": "not_assessed", "integrated_task": "not_run",
        "cli_tests": "not_requested",
    }
    try:
        execute(args, report)
    except KeyboardInterrupt:
        report["failure"] = {"code": "RUN_INTERRUPTED"}
    except helper.Failure as error:
        report["failure"] = {"code": error.code, "phase": error.phase}
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
        report["failure"] = {"code": "REVIEW_INPUT_OR_EXECUTION_ERROR", "exception_type": type(error).__name__}
    report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    try:
        helper.write_report(args.report, report)
    except (OSError, ValueError, TypeError):
        print(json.dumps({"status": "failed", "failure": "REPORT_UNWRITABLE"}))
        return 2
    print(json.dumps({"status": report["status"], "baseline_restored": report.get("baseline_restored"),
                      "failure": report.get("failure"),
                      "core_tests_passed": sum(row["passed"] for row in report.get("core_tests", [])),
                      "differential": report.get("baseline_differential", {}).get("summary")}, sort_keys=True))
    return 0 if report["status"] == "passed" else 2


if __name__ == "__main__":
    sys.exit(main())
