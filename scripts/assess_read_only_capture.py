#!/usr/bin/env python3
"""Assess the pinned PR299 native capture corpus using separately retained files.

This local diagnostic checks byte links, observed effects and finite fixture
criteria. It is not an arbitrary production intake, authenticated provenance,
task acceptance, CLI delivery proof or a filesystem durability guarantee.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from types import MappingProxyType


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("capture_finite_criteria", ROOT / "scripts/assess_read_only_result.py")
finite = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(finite)
support = finite.support

ANSWER = "final-output.txt"
RECEIPT = "readiness-receipt.json"
TRACE = "learning-trace.json"
INDEX = "capture-index.json"
AUDIT = "audit.jsonl"
REQUIRED_FILES = (INDEX, RECEIPT, TRACE, ANSWER)
BASE_REVISION = "6df7a605e608c68e031e5d11323b29e70058c4bf"
BASE_TREE = "73fb41af7e5ae6da1094fd854550e06741a4c799"
CANDIDATE_TREE = "8531535495dcda0cd430c118ee318395d2fe5445"
MANIFEST_SHA256 = "545a20a31749556d07117ff41191636f0fc4e7388e144dc62aa8e4e821cb9e11"
RUNNER_SHA256 = "982a9004cbaaa59262a6121f3815812139e185159d8ebb5c09de65bb6d6f595c"
NATIVE_TEST = "work_item::capture::integration_tests::actual_reads_retain_separate_bundles_and_protected_sources_after_capture"
PROFILE = "published-pr299-native-capture"
V2_PROFILE = "published-pr299-capture-owned-audit-v2"
V2_CANDIDATE_TREE = "c517534d8fa355474917ec01e5b98e7afc2ec770"
V2_MANIFEST_SHA256 = "f2e7cc22e7b22d8b4fcf99f177ae8e7596072dbe60206f6d4fa03ee8fcb05b17"
V2_RUNNER_SHA256 = "f92194febc1aa32cf8035841c27c8870c536383a86fdd2f2060048adfa3b87f8"
MAX_FILE = finite.MAX_OUTPUT
MAX_REPORT = finite.MAX_REPORT
MAX_ITEMS = finite.MAX_ITEMS
MAX_JSON_DEPTH = 64
CAPTURE_ID = re.compile(r"capture-[0-9a-f]+-[0-9a-f]+-[0-9a-f]+\Z")
SHORT_HASH = re.compile(r"[0-9a-f]{16}\Z")
CHECKS = ("input_profile", "evidence_identity", "capture_integrity", "capture_join",
          "retention_observation", "native_completion", "declared_expectation", "audit_trace",
          "executed_tool_scope", "native_measurement", "protected_files", "retained_output")
INDEX_KEYS = frozenset(("format_version", "capture_id", "identity_scope", "capture_complete",
                        "task_acceptance", "task_id", "contract_digest", "measured_at", "produced_by",
                        "workspace", "worktree_sha", "trace_id", "native_outcome", "delivery_refusal",
                        "final_output", "receipt", "learning_trace"))
RECEIPT_KEYS = frozenset(("schema", "measured_at", "produced_by", "task_id", "contractDigest",
                          "contract", "worktree", "mc_usage", "tool_calls", "effect", "denials",
                          "ground_truth", "run"))
TRACE_KEYS = frozenset(("schema", "recorded_at", "produced_by", "task_id", "trace_id", "worktree_sha",
                        "contract", "capability_set", "capability_witness", "steps", "outcome", "cost",
                        "receipt", "verification", "audit"))
OBS_KEYS = frozenset(("case", "native_outcome", "native_effect", "exact_final_output", "artifacts",
                      "audit", "protected_source", "task_acceptance", "authority", "connector"))
RUN_KEYS = frozenset(("completed", "reason", "turns", "compactions", "detail"))
STEP_KEYS = frozenset(("seq", "invocation_id", "tool", "decision", "layer", "outcome", "input_hash",
                       "output_hash", "admitted_by_contract"))
# Selection is explicit and per assessment. No data-driven profile fallback,
# global pin replacement or conversion of a v2 report into invented v1 fields.
PROFILES = MappingProxyType({
    PROFILE: MappingProxyType({
        "index_version": 1, "required_files": REQUIRED_FILES, "index_keys": INDEX_KEYS,
        "manifest_sha256": MANIFEST_SHA256, "candidate_tree": CANDIDATE_TREE,
        "phase_id": "full-output-proposal", "phase_restoration": True,
    }),
    V2_PROFILE: MappingProxyType({
        "index_version": 2, "required_files": (*REQUIRED_FILES, AUDIT),
        "index_keys": INDEX_KEYS | {"audit"}, "manifest_sha256": V2_MANIFEST_SHA256,
        "candidate_tree": V2_CANDIDATE_TREE,
        "phase_id": "full-audit-capture-proposal", "phase_restoration": False,
    }),
})


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(raw):
    return "sha256:" + sha(raw)


def mapping(value):
    return value if isinstance(value, dict) else {}


def count(value, maximum=MAX_ITEMS):
    return type(value) is int and 0 <= value <= maximum


def text_value(value, maximum=4096):
    return isinstance(value, str) and 0 < len(value) <= maximum and "\0" not in value


def prefixed_hash(value):
    return isinstance(value, str) and value.startswith("sha256:") and finite.is_hash(value[7:])


def same(left, right):
    """JSON equality without treating booleans as integer observations."""
    try:
        return json.dumps(left, sort_keys=True, ensure_ascii=True, allow_nan=False) == json.dumps(
            right, sort_keys=True, ensure_ascii=True, allow_nan=False)
    except (TypeError, ValueError, RecursionError, OverflowError):
        return False


def load_json(raw):
    """Keep strict duplicate/constant handling and reject exponent overflow."""
    def finite_float(token):
        value = float(token)
        if not math.isfinite(value):
            raise ValueError("non-finite JSON number")
        return value
    value = json.loads(raw, object_pairs_hook=support.strict_object,
                       parse_constant=support.invalid_constant, parse_float=finite_float)
    pending = [(value, 0)]
    while pending:
        item, depth = pending.pop()
        if depth > MAX_JSON_DEPTH:
            raise ValueError("JSON depth limit")
        if isinstance(item, str):
            # Escaped lone surrogates are Python strings but not native UTF-8
            # String values. Repaired descriptors cannot make them supported.
            item.encode("utf-8", errors="strict")
        elif isinstance(item, dict):
            pending.extend((key, depth + 1) for key in item)
            pending.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            pending.extend((child, depth + 1) for child in item)
    return value


class Assessment:
    def __init__(self, profile=PROFILE):
        self.profile_name = profile
        self.profile = PROFILES[profile]
        self.visited = set()
        self.findings = {name: {"refusals": [], "unknown": [], "measurements": {}} for name in CHECKS}
        self.report = {
            "version": 1, "check": "read-only-capture", "profile": profile, "status": "unmeasured",
            "scope": "pinned native capture corpus, explicit retained files and selected post-retention protected measurements",
            "evidence_origin": "caller-supplied local reports and files; provenance is not authenticated",
            "identity_scope": "local_capture", "task_acceptance": "not_assessed", "authority": "not_assessed",
            "issuer_authentication": "not_assessed", "semantic_claims": "not_assessed",
            "capability_enforcement": "not_assessed", "cli_delivery": "not_assessed",
            "crash_durability": "not_assessed", "raw_content_emitted": False,
        }

    def mark(self, name, code, *, refused=False):
        self.visited.add(name)
        self.findings[name]["refusals" if refused else "unknown"].append(code)

    def visit(self, *names):
        self.visited.update(names)

    def fields(self, value, expected):
        self.visit("input_profile")
        if not isinstance(value, dict) or set(value) != set(expected):
            self.mark("input_profile", "UNSUPPORTED_OR_MISSING_FIELDS")
        return mapping(value)

    def equal(self, name, values, code, *, missing=None):
        if any(value is missing for value in values):
            self.mark(name, code + "_UNMEASURED")
        elif not all(same(values[0], value) for value in values[1:]):
            self.mark(name, code + "_MISMATCH", refused=True)

    def finish(self):
        self.report["criteria"] = {
            name: finite.criterion(row["refusals"], row["unknown"] if name in self.visited else ["CRITERION_NOT_EVALUATED"], **row["measurements"])
            for name, row in self.findings.items()
        }
        states = [row["status"] for row in self.report["criteria"].values()]
        self.report["status"] = "refused" if "refused" in states else "unmeasured" if "unmeasured" in states else "satisfied"
        return self.report


def parse_object(ctx, raw):
    if not isinstance(raw, bytes):
        return {}
    try:
        value = load_json(raw)
        if not isinstance(value, dict):
            raise ValueError()
        return value
    except (ValueError, TypeError, UnicodeError, RecursionError, support.Failure):
        ctx.mark("input_profile", "ARTIFACT_JSON_INVALID")
        return {}


def actual_artifacts(ctx, artifacts, states):
    required = ctx.profile["required_files"]
    if not isinstance(artifacts, dict) or set(artifacts) - set(required):
        ctx.mark("input_profile", "ARTIFACT_SET_UNSUPPORTED")
    artifacts, states = mapping(artifacts), mapping(states)
    if set(states) - set(required):
        ctx.mark("input_profile", "ARTIFACT_STATE_UNSUPPORTED")
    result = {}
    for name in required:
        raw = artifacts.get(name)
        state = states.get(name, "read" if isinstance(raw, bytes) else "missing")
        if state == "missing":
            ctx.mark("capture_integrity", "REQUIRED_CAPTURE_FILE_MISSING", refused=True)
        elif state == "unreadable":
            ctx.mark("capture_integrity", "CAPTURE_FILE_UNREADABLE")
        elif state != "read":
            ctx.mark("input_profile", "ARTIFACT_STATE_UNSUPPORTED")
        if state == "read" and not isinstance(raw, bytes) or state != "read" and raw is not None:
            ctx.mark("input_profile", "ARTIFACT_STATE_INCONSISTENT")
        if isinstance(raw, bytes) and len(raw) <= MAX_FILE:
            result[name] = raw
        else:
            result[name] = None
            if isinstance(raw, bytes):
                ctx.mark("input_profile", "ARTIFACT_SIZE_LIMIT")
    return result


def link(ctx, descriptor, raw, name, finding="capture_integrity"):
    descriptor = ctx.fields(descriptor, {"path", "sha256", "bytes"})
    if descriptor.get("path") != name:
        ctx.mark(finding, "ARTIFACT_NAME_MISMATCH", refused="path" in descriptor)
    if not isinstance(raw, bytes):
        ctx.mark(finding, "ARTIFACT_BYTES_UNMEASURED")
        return
    size, claimed = descriptor.get("bytes"), descriptor.get("sha256")
    if not count(size, MAX_FILE) or not isinstance(claimed, str) or not claimed.startswith("sha256:") or not finite.is_hash(claimed[7:]):
        ctx.mark(finding, "ARTIFACT_DESCRIPTOR_INCOMPLETE")
    elif size != len(raw) or claimed != digest(raw):
        ctx.mark(finding, "ARTIFACT_BYTES_MISMATCH", refused=True)


def output_bytes_criterion(ctx, output, criteria):
    if not isinstance(output, bytes):
        ctx.mark("retained_output", "OUTPUT_UNREADABLE_OR_MISSING")
        return
    ctx.report["retained_output"] = {"sha256": sha(output), "bytes": len(output)}
    if sha(output) != criteria["expected_output_sha256"] or len(output) != criteria["expected_output_bytes"]:
        ctx.mark("retained_output", "OUTPUT_CRITERION_MISMATCH", refused=True)
    try:
        text = output.decode("utf-8", errors="strict")
        if not text.strip():
            ctx.mark("retained_output", "OUTPUT_EMPTY", refused=True)
    except UnicodeError:
        ctx.mark("retained_output", "OUTPUT_NOT_UTF8", refused=True)


def output_criterion(ctx, output, index, observation):
    if not isinstance(output, bytes):
        return
    final = ctx.fields(index.get("final_output"), {"state", "artifact"})
    if final.get("state") in ("absent", "empty", "whitespace"):
        ctx.mark("retained_output", "OUTPUT_NOT_DELIVERED", refused=True)
    elif final.get("state") != "present":
        ctx.mark("retained_output", "OUTPUT_STATE_UNMEASURED")
    if isinstance(observation.get("exact_final_output"), str):
        try:
            if observation["exact_final_output"].encode("utf-8", errors="strict") != output:
                ctx.mark("retained_output", "OUTPUT_NATIVE_TEXT_MISMATCH", refused=True)
        except UnicodeError:
            ctx.mark("retained_output", "OUTPUT_NATIVE_TEXT_MISMATCH", refused=True)
    else:
        ctx.mark("retained_output", "OUTPUT_NATIVE_TEXT_UNMEASURED")
    ctx.visit("retained_output")


def captured_stream(ctx, value, finding):
    value = mapping(value)
    try:
        raw = value["utf8"].encode("utf-8", errors="strict")
    except (KeyError, AttributeError, UnicodeError):
        ctx.mark(finding, "RAW_STREAM_UNMEASURED")
        return None
    if len(raw) > MAX_REPORT:
        ctx.mark(finding, "RAW_STREAM_SIZE_LIMIT")
        return None
    if type(value.get("raw_bytes")) is not int or not finite.is_hash(value.get("raw_sha256")):
        ctx.mark(finding, "RAW_STREAM_DESCRIPTOR_UNMEASURED")
    elif value["raw_bytes"] != len(raw) or value["raw_sha256"] != sha(raw):
        ctx.mark(finding, "RAW_STREAM_MISMATCH", refused=True)
    return raw


def source_detail(ctx, source, expected_owned, expected_changed, expected_added, index_hash):
    source = mapping(source)
    observed = source.get("owned_files")
    if not isinstance(observed, dict) or not expected_owned:
        ctx.mark("evidence_identity", "OWNED_SOURCE_UNMEASURED")
    elif not same(observed, expected_owned):
        ctx.mark("evidence_identity", "OWNED_SOURCE_MISMATCH", refused=True)
    for field, expected in (("changed_files", expected_changed), ("added_files", expected_added)):
        if not isinstance(source.get(field), list):
            ctx.mark("evidence_identity", "SOURCE_CHANGE_SET_UNMEASURED")
        elif not same(source[field], expected):
            ctx.mark("evidence_identity", "SOURCE_CHANGE_SET_MISMATCH", refused=True)
    actual_index = source.get("index_sha256")
    if not finite.is_hash(actual_index) or not finite.is_hash(index_hash):
        ctx.mark("evidence_identity", "SOURCE_INDEX_UNMEASURED")
    elif actual_index != index_hash:
        ctx.mark("evidence_identity", "SOURCE_INDEX_MISMATCH", refused=True)


def native_observation(ctx, report, manifest_raw, index, artifacts, criteria):
    report = mapping(report)
    if type(report.get("version")) is not int or report.get("version") != 1:
        ctx.mark("input_profile", "NATIVE_REPORT_VERSION_UNSUPPORTED")
    if report.get("status") != "passed":
        ctx.mark("evidence_identity", "NATIVE_REPORT_STATUS_UNCONFIRMED")
    profile = ctx.profile
    if ctx.profile_name == V2_PROFILE:
        for field, expected in (("runner_sha256", V2_RUNNER_SHA256),
                                ("source_guard_sha256", RUNNER_SHA256)):
            if field not in report:
                ctx.mark("evidence_identity", "OUTER_RUNNER_IDENTITY_UNMEASURED")
            elif report[field] != expected:
                ctx.mark("evidence_identity", "OUTER_RUNNER_IDENTITY_MISMATCH", refused=True)
        # The candidate is a real nested section, not a synthetic v1 report.
        # Its restoration observations are at candidate.source_after only.
        report = mapping(report.get("candidate"))
        if report.get("status") != "passed":
            ctx.mark("evidence_identity", "NATIVE_CANDIDATE_STATUS_UNCONFIRMED")
    manifest = parse_object(ctx, manifest_raw)
    actual_manifest_hash = sha(manifest_raw) if isinstance(manifest_raw, bytes) else None
    inputs = mapping(report.get("inputs"))
    for actual, expected in ((actual_manifest_hash, profile["manifest_sha256"]),
                             (criteria["manifest_sha256"], profile["manifest_sha256"]),
                             (criteria["source_revision"], BASE_REVISION),
                             (manifest.get("base_revision"), BASE_REVISION),
                             (manifest.get("base_tree"), BASE_TREE),
                             (manifest.get("proposed_tree"), profile["candidate_tree"]),
                             (inputs.get("manifest_sha256"), profile["manifest_sha256"]),
                             (inputs.get("runner_sha256"), RUNNER_SHA256)):
        if actual is None:
            ctx.mark("evidence_identity", "SOURCE_IDENTITY_UNMEASURED")
        elif actual != expected:
            ctx.mark("evidence_identity", "SOURCE_IDENTITY_MISMATCH", refused=True)
    if not manifest or not isinstance(inputs.get("manifest"), dict):
        ctx.mark("evidence_identity", "EMBEDDED_MANIFEST_UNMEASURED")
    elif not same(inputs["manifest"], manifest):
        ctx.mark("evidence_identity", "EMBEDDED_MANIFEST_MISMATCH", refused=True)
    patch = captured_stream(ctx, inputs.get("patch"), "evidence_identity")
    if isinstance(patch, bytes) and sha(patch) != manifest.get("patch_sha256"):
        ctx.mark("evidence_identity", "PATCH_IDENTITY_MISMATCH", refused=True)
    phases = report.get("phases")
    if not isinstance(phases, list) or len(phases) > MAX_ITEMS:
        ctx.mark("retention_observation", "CAPTURE_PHASE_UNMEASURED")
        return {}
    selected = [p for p in phases if isinstance(p, dict) and p.get("id") == profile["phase_id"]]
    if len(selected) != 1:
        ctx.mark("retention_observation", "CAPTURE_PHASE_AMBIGUOUS_OR_MISSING")
        return {}
    phase = selected[0]
    if phase.get("checks_passed") is not True or phase.get("executables_unchanged_during_tests") is not True:
        ctx.mark("evidence_identity", "NATIVE_PHASE_UNCONFIRMED")
    for key in ("source_before_build", "source_after_checks"):
        source = mapping(phase.get(key))
        for field, expected in (("head", BASE_REVISION), ("head_tree", BASE_TREE), ("working_tree", profile["candidate_tree"])):
            if field not in source:
                ctx.mark("evidence_identity", "SOURCE_TREE_UNMEASURED")
            elif source[field] != expected:
                ctx.mark("evidence_identity", "SOURCE_TREE_MISMATCH", refused=True)
        if source.get("branch") != "main" or source.get("index_clean") is not True:
            ctx.mark("evidence_identity", "SOURCE_STATE_UNCONFIRMED")
    if not same(phase.get("source_before_build"), phase.get("source_after_checks")):
        ctx.mark("evidence_identity", "SOURCE_STATE_MISMATCH", refused=True)
    if not same(report.get("source_before"), report.get("source_after")):
        ctx.mark("evidence_identity", "SOURCE_RESTORATION_MISMATCH", refused=True)
    restored_sources = [report.get("source_before"), report.get("source_after")]
    if profile["phase_restoration"]:
        restored_sources.append(phase.get("source_after_restore"))
    for source in map(mapping, restored_sources):
        for field, expected in (("head", BASE_REVISION), ("head_tree", BASE_TREE), ("working_tree", BASE_TREE)):
            if field not in source:
                ctx.mark("evidence_identity", "BASELINE_IDENTITY_UNMEASURED")
            elif source[field] != expected:
                ctx.mark("evidence_identity", "BASELINE_IDENTITY_MISMATCH", refused=True)
        if (source.get("branch") != "main" or source.get("index_clean") is not True
                or source.get("tracked_clean") is not True or source.get("source_equals_head") is not True
                or source.get("changed_files") != [] or source.get("added_files") != []
                or not finite.is_hash(source.get("index_sha256"))):
            ctx.mark("evidence_identity", "BASELINE_STATE_UNCONFIRMED")
    if profile["phase_restoration"] and not same(report.get("source_before"), phase.get("source_after_restore")):
        ctx.mark("evidence_identity", "PHASE_RESTORATION_UNCONFIRMED")
    files = mapping(manifest.get("files"))
    baseline_owned, candidate_owned = {}, {}
    for name, value in files.items():
        value = mapping(value)
        candidate_owned[name] = {"sha256": value.get("after_sha256"), "git_blob": value.get("after_blob")}
        if value.get("before_blob") is not None:
            baseline_owned[name] = {"sha256": value.get("before_sha256"), "git_blob": value.get("before_blob")}
    original_index = mapping(report.get("source_before")).get("index_sha256")
    for source in restored_sources:
        source_detail(ctx, source, baseline_owned, [], [], original_index)
    for source in (phase.get("source_before_build"), phase.get("source_after_checks")):
        source_detail(ctx, source, candidate_owned, sorted(baseline_owned), sorted(set(candidate_owned) - set(baseline_owned)), original_index)
    tests = phase.get("native_tests")
    commands = phase.get("commands")
    if not isinstance(tests, list) or not isinstance(commands, list) or max(len(tests), len(commands)) > MAX_ITEMS:
        ctx.mark("retention_observation", "NATIVE_TEST_UNMEASURED")
        return {}
    rows = [t for t in tests if isinstance(t, dict) and t.get("suite") == "arcana_cli" and t.get("filter") == "work_item::"]
    calls = [c for c in commands if isinstance(c, dict) and c.get("label") == "native-arcana_cli-work_item::"]
    if len(rows) != 1 or len(calls) != 1:
        ctx.mark("retention_observation", "NATIVE_TEST_AMBIGUOUS_OR_MISSING")
        return {}
    row, call = rows[0], calls[0]
    names = row.get("test_names")
    count_names = ("passed", "failed", "ignored", "measured", "filtered_out")
    valid_counts = all(count(row.get(key)) for key in count_names)
    test_ok = (row.get("check_passed") is True and type(row.get("exit_code")) is int and row["exit_code"] == 0
               and type(call.get("exit_code")) is int and call["exit_code"] == 0 and valid_counts
               and row["failed"] == row["measured"] == 0 and row["passed"] > 0
               and isinstance(names, list) and all(isinstance(x, str) for x in names)
               and names.count(NATIVE_TEST) == 1 and len(set(names)) == len(names)
               and row["passed"] + row["failed"] + row["ignored"] == len(names))
    if not test_ok:
        ctx.mark("retention_observation", "CAPTURE_FINISH_OBSERVATION_UNCONFIRMED")
    streams = [captured_stream(ctx, call.get(name), "retention_observation") for name in ("stdout", "stderr")]
    summaries = re.findall(rb"test result: (\w+)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out", streams[0] or b"")
    if (len(summaries) != 1 or summaries[0][0] != b"ok" or not valid_counts
            or [int(value) for value in summaries[0][1:]] != [row.get(key) for key in count_names]):
        ctx.mark("retention_observation", "NATIVE_TEST_SUMMARY_UNCONFIRMED")
        test_ok = False
    printed = []
    for raw in streams:
        if raw is None:
            continue
        # Rust println frames these markers with LF. Unicode separators can
        # occur inside valid JSON strings and must not become fake records.
        for line in raw.decode("utf-8").split("\n"):
            if "CAPTURE_OBSERVATION " in line:
                try:
                    value = load_json(line.split("CAPTURE_OBSERVATION ", 1)[1])
                    if not isinstance(value, dict):
                        raise ValueError()
                    printed.append(value)
                except (ValueError, TypeError, RecursionError, support.Failure):
                    ctx.mark("retention_observation", "CAPTURE_MARKER_INVALID")
    observations = row.get("capture_observations")
    if not isinstance(observations, list) or not 0 < len(observations) <= MAX_ITEMS:
        ctx.mark("retention_observation", "CAPTURE_OBSERVATION_UNMEASURED")
        return {}
    if not same(observations, printed):
        ctx.mark("retention_observation", "CAPTURE_MARKER_MISMATCH", refused=True)
    candidates = []
    for observation in observations:
        entries = mapping(observation).get("artifacts")
        if not isinstance(entries, list) or len(entries) > MAX_ITEMS:
            continue
        matching = [e for e in entries if isinstance(e, dict) and e.get("path") == INDEX]
        if len(matching) != 1 or not isinstance(matching[0].get("utf8"), str):
            continue
        try:
            native_index = parse_object(ctx, matching[0]["utf8"].encode("utf-8"))
        except UnicodeError:
            ctx.mark("capture_integrity", "NATIVE_INDEX_CONTENT_UNMEASURED")
            continue
        if native_index.get("capture_id") == index.get("capture_id") and text_value(index.get("capture_id")):
            candidates.append(observation)
    if len(candidates) != 1:
        ctx.mark("retention_observation", "CAPTURE_ID_AMBIGUOUS_OR_MISSING")
        return {}
    observation = ctx.fields(candidates[0], OBS_KEYS)
    entries = observation.get("artifacts", [])
    required = profile["required_files"]
    paths = [mapping(x).get("path") for x in entries]
    if (len(entries) != len(required) or any(not isinstance(path, str) for path in paths)
            or Counter(paths) != Counter(required)):
        ctx.mark("capture_integrity", "NATIVE_ARTIFACT_SET_UNCONFIRMED")
    for name in required:
        matching = [e for e in entries if isinstance(e, dict) and e.get("path") == name]
        if len(matching) != 1:
            ctx.mark("capture_integrity", "NATIVE_ARTIFACT_AMBIGUOUS_OR_MISSING")
            continue
        entry = ctx.fields(matching[0], {"path", "bytes", "sha256", "utf8"})
        link(ctx, {k: entry.get(k) for k in ("path", "bytes", "sha256")}, artifacts[name], name)
        try:
            retained = entry["utf8"].encode("utf-8", errors="strict")
            if isinstance(artifacts[name], bytes) and retained != artifacts[name]:
                ctx.mark("capture_integrity", "NATIVE_ARTIFACT_CONTENT_MISMATCH", refused=True)
        except (KeyError, AttributeError, UnicodeError):
            ctx.mark("capture_integrity", "NATIVE_ARTIFACT_CONTENT_UNMEASURED")
    if test_ok and same(observations, printed):
        ctx.findings["retention_observation"]["measurements"]["component_finish_marker_observed"] = True
    ctx.report["expected_runtime_identity"] = {"base_revision": BASE_REVISION, "candidate_tree": profile["candidate_tree"],
                                               "manifest_sha256": profile["manifest_sha256"]}
    ctx.visit("evidence_identity", "retention_observation")
    return observation


def capture_join(ctx, index, receipt, trace, observation, artifacts):
    ctx.fields(index, ctx.profile["index_keys"])
    ctx.fields(receipt, RECEIPT_KEYS)
    ctx.fields(trace, TRACE_KEYS)
    if type(index.get("format_version")) is not int or index.get("format_version") != ctx.profile["index_version"]:
        ctx.mark("input_profile", "CAPTURE_VERSION_UNSUPPORTED")
    if receipt.get("schema") != "ReadinessReceipt/v1" or trace.get("schema") != "LearningTraceCandidate/v1":
        ctx.mark("input_profile", "RECEIPT_OR_TRACE_SCHEMA_UNSUPPORTED")
    if index.get("identity_scope") != "local_capture" or index.get("task_acceptance") != "not_assessed":
        ctx.mark("input_profile", "CAPTURE_SCOPE_UNSUPPORTED")
    identity = index.get("capture_id")
    if not isinstance(identity, str) or not CAPTURE_ID.fullmatch(identity):
        ctx.mark("capture_join", "CAPTURE_ID_UNMEASURED")
    else:
        ctx.report["capture_id"] = identity
    if index.get("capture_complete") is False:
        ctx.mark("retention_observation", "CAPTURE_INCOMPLETE", refused=True)
    elif index.get("capture_complete") is not True:
        ctx.mark("retention_observation", "CAPTURE_COMPLETION_UNMEASURED")
    if "delivery_refusal" not in index:
        ctx.mark("retention_observation", "DELIVERY_REFUSAL_UNMEASURED")
    elif index["delivery_refusal"] is not None:
        ctx.mark("retention_observation", "DELIVERY_REFUSED", refused=True)
    for descriptor, name in ((index.get("receipt"), RECEIPT), (index.get("learning_trace"), TRACE),
                              (mapping(index.get("final_output")).get("artifact"), ANSWER)):
        link(ctx, descriptor, artifacts[name], name)
    trace_receipt = ctx.fields(trace.get("receipt"), {"path", "digest"})
    if isinstance(artifacts[RECEIPT], bytes):
        if trace_receipt.get("digest") is None:
            ctx.mark("capture_join", "TRACE_RECEIPT_DIGEST_UNMEASURED")
        elif trace_receipt["digest"] != digest(artifacts[RECEIPT]):
            ctx.mark("capture_join", "TRACE_RECEIPT_DIGEST_MISMATCH", refused=True)
    path = trace_receipt.get("path")
    if not text_value(path) or not text_value(identity):
        ctx.mark("capture_join", "TRACE_RECEIPT_PATH_UNMEASURED")
    elif PurePosixPath(path).parts[-2:] != (identity, RECEIPT):
        ctx.mark("capture_join", "TRACE_CAPTURE_PATH_MISMATCH", refused=True)
    for fields in (("task_id", "task_id", "task_id"), ("produced_by", "produced_by", "produced_by"),
                   ("measured_at", "measured_at", "recorded_at")):
        values = [obj.get(key) for obj, key in zip((index, receipt, trace), fields)]
        ctx.equal("capture_join", values, "CAPTURE_IDENTITY")
        if not all(text_value(value) for value in values):
            ctx.mark("capture_join", "CAPTURE_IDENTITY_UNMEASURED")
    receipt_contract = ctx.fields(receipt.get("contract"), {"source", "origin", "digest_preimage",
        "verified_against_live_endpoint", "kc2_revision", "kc2_snapshot", "allowlist", "allowlist_source"})
    trace_contract = ctx.fields(trace.get("contract"), {"digest", "source", "origin", "verified_against_live_endpoint",
        "source_is_argana", "kc2_revision", "kc2_snapshot", "allowlist", "allowlist_source"})
    digests = [index.get("contract_digest"), receipt.get("contractDigest"), trace_contract.get("digest")]
    ctx.equal("capture_join", digests, "CONTRACT_DIGEST")
    if not all(prefixed_hash(value) for value in digests):
        ctx.mark("capture_join", "CONTRACT_DIGEST_UNMEASURED")
    for key in ("source", "origin", "verified_against_live_endpoint", "kc2_revision", "kc2_snapshot", "allowlist", "allowlist_source"):
        if key not in receipt_contract or key not in trace_contract:
            ctx.mark("capture_join", "CONTRACT_CONTEXT_UNMEASURED")
        elif not same(receipt_contract[key], trace_contract[key]):
            ctx.mark("capture_join", "CONTRACT_CONTEXT_MISMATCH", refused=True)
    for contract in (receipt_contract, trace_contract):
        allowlist = contract.get("allowlist")
        if (contract.get("source") != "file" or not text_value(contract.get("origin"))
                or contract.get("verified_against_live_endpoint") is not False
                or not isinstance(allowlist, list) or len(allowlist) > MAX_ITEMS
                or any(not text_value(x, 128) for x in allowlist)
                or len(set(allowlist)) != len(allowlist) or not text_value(contract.get("allowlist_source"))):
            ctx.mark("capture_join", "CONTRACT_CONTEXT_UNSUPPORTED")
    if receipt_contract.get("digest_preimage") != "projection" or trace_contract.get("source_is_argana") is not False:
        ctx.mark("capture_join", "CONTRACT_CONTEXT_UNSUPPORTED")
    ctx.fields(receipt.get("worktree"), {"path", "sha"})
    ctx.equal("capture_join", [index.get("workspace"), mapping(receipt.get("worktree")).get("path")], "WORKSPACE")
    if not all("worktree_sha" in obj for obj in (index, trace)) or "sha" not in mapping(receipt.get("worktree")):
        ctx.mark("capture_join", "WORKTREE_IDENTITY_UNMEASURED")
    elif not same(index["worktree_sha"], trace["worktree_sha"]) or not same(index["worktree_sha"], receipt["worktree"]["sha"]):
        ctx.mark("capture_join", "WORKTREE_IDENTITY_MISMATCH", refused=True)
    for value in (index.get("worktree_sha"), trace.get("worktree_sha"), mapping(receipt.get("worktree")).get("sha")):
        if value is not None and (not isinstance(value, str) or not finite.REVISION.fullmatch(value)):
            ctx.mark("capture_join", "WORKTREE_IDENTITY_UNSUPPORTED")
    expected_trace = f"{index.get('task_id')}@{index.get('measured_at')}"
    ctx.equal("capture_join", [index.get("trace_id"), trace.get("trace_id"), expected_trace], "TRACE_IDENTITY")
    run = ctx.fields(receipt.get("run"), RUN_KEYS)
    native = ctx.fields(index.get("native_outcome"), RUN_KEYS)
    if not RUN_KEYS <= set(run) or not RUN_KEYS <= set(native):
        ctx.mark("capture_join", "NATIVE_OUTCOME_UNMEASURED")
    elif not same(run, native):
        ctx.mark("capture_join", "NATIVE_OUTCOME_MISMATCH", refused=True)
    outcome = ctx.fields(trace.get("outcome"), {"completed", "reason", "detail", "turns", "executed",
                                                  "attempted", "denied", "negative", "negative_reason"})
    for value in (run, native, outcome):
        if not count(value.get("turns"), 2**32 - 1):
            ctx.mark("capture_join", "NATIVE_TURNS_UNMEASURED")
        if "detail" not in value or value["detail"] is not None and not isinstance(value["detail"], str):
            ctx.mark("capture_join", "NATIVE_DETAIL_UNMEASURED")
    for value in (run, native):
        if not count(value.get("compactions"), 2**32 - 1):
            ctx.mark("capture_join", "NATIVE_COMPACTIONS_UNMEASURED")
    witness = ctx.fields(trace.get("capability_witness"), {"driver_set", "agrees"})
    expected_negative = None
    if outcome.get("completed") is False:
        expected_negative = (True, "run_did_not_complete")
    elif outcome.get("completed") is True and type(witness.get("agrees")) is bool:
        expected_negative = (False, None) if witness["agrees"] else (True, "capability_witness_disagreed")
    if expected_negative is None or type(outcome.get("negative")) is not bool or "negative_reason" not in outcome:
        ctx.mark("capture_join", "TRACE_NEGATIVE_OUTCOME_UNMEASURED")
    elif (outcome["negative"], outcome["negative_reason"]) != expected_negative:
        ctx.mark("capture_join", "TRACE_NEGATIVE_OUTCOME_MISMATCH", refused=True)
    observed = ctx.fields(observation.get("native_outcome"), {"completed", "reason"})
    for key in ("completed", "reason", "detail", "turns"):
        if key not in run or key not in outcome:
            ctx.mark("capture_join", "TRACE_OUTCOME_UNMEASURED")
        elif not same(run[key], outcome[key]):
            ctx.mark("capture_join", "TRACE_OUTCOME_MISMATCH", refused=True)
    for key in ("completed", "reason"):
        if key not in run or key not in observed:
            ctx.mark("capture_join", "OBSERVED_OUTCOME_UNMEASURED")
        elif not same(run[key], observed[key]):
            ctx.mark("capture_join", "OBSERVED_OUTCOME_MISMATCH", refused=True)
    for value in (run, native, outcome, observed):
        if value.get("completed") is False:
            ctx.mark("native_completion", "RUN_DID_NOT_COMPLETE", refused=True)
        elif value.get("completed") is not True:
            ctx.mark("native_completion", "COMPLETION_UNMEASURED")
        if not text_value(value.get("reason"), 128):
            ctx.mark("native_completion", "COMPLETION_UNMEASURED")
        elif value["reason"] != "Completed":
            ctx.mark("native_completion", "RUN_DID_NOT_COMPLETE", refused=True)
    effect = ctx.fields(receipt.get("effect"), finite.EFFECT_KEYS)
    if not finite.EFFECT_KEYS <= set(effect) or not isinstance(observation.get("native_effect"), dict):
        ctx.mark("capture_join", "OBSERVED_EFFECT_UNMEASURED")
    elif not same(effect, observation["native_effect"]):
        ctx.mark("capture_join", "OBSERVED_EFFECT_MISMATCH", refused="native_effect" in observation)
    ctx.visit("capture_integrity", "capture_join", "native_completion")
    return effect


def measured_effect(ctx, effect, criteria):
    identity = ctx.findings["evidence_identity"]
    if identity["refusals"] or identity["unknown"]:
        ctx.mark("native_measurement", "PINNED_EFFECT_PROFILE_UNCONFIRMED")
    expectation = effect.get("expectation")
    if expectation is None:
        ctx.mark("declared_expectation", "EXPECTATION_UNMEASURED")
    elif expectation != criteria["expectation"]:
        ctx.mark("declared_expectation", "EXPECTATION_MISMATCH", refused=True)
    digests = [effect.get(k) for k in ("tree_digest_before", "tree_digest_after")]
    valid = all(isinstance(x, str) and x.startswith("sha256:") and finite.is_hash(x[7:]) for x in digests)
    changed = effect.get("tree_changed")
    if changed is True:
        ctx.mark("native_measurement", "NATIVE_TREE_CHANGED", refused=True)
    if not valid or type(changed) is not bool or changed != (digests[0] != digests[1]):
        ctx.mark("native_measurement", "NATIVE_MEASUREMENT_INCOMPLETE_OR_INCONSISTENT")
    elif changed is False and (type(effect.get("changed_count")) is not int or effect["changed_count"] != 0 or effect.get("changed_paths") != []):
        ctx.mark("native_measurement", "NATIVE_CHANGED_SUMMARY_INCONSISTENT")
    ctx.findings["native_measurement"]["measurements"]["completeness_derivation"] = "non-null digests in the pinned Effect reported_digest profile; snapshot precedes retention"
    ctx.visit("declared_expectation", "native_measurement")


def protected_criterion(ctx, observation, criteria):
    protected = ctx.fields(observation.get("protected_source"), {"path", "before_bytes", "after_bytes",
                                                                "before_sha256", "after_sha256", "after_scope"})
    expected = {row["id"]: row for row in criteria["protected_files"]}
    identity = protected.get("path")
    if len(expected) != 1 or not isinstance(identity, str) or identity not in expected:
        ctx.mark("protected_files", "PROTECTED_COVERAGE_UNCONFIRMED")
    if protected.get("after_scope") != "after full capture.finish":
        ctx.mark("protected_files", "POST_RETENTION_MEASUREMENT_UNCONFIRMED")
    if isinstance(identity, str) and identity in expected:
        want = expected[identity]
        for phase in ("before", "after"):
            value, size = protected.get(phase + "_sha256"), protected.get(phase + "_bytes")
            if not isinstance(value, str) or not value.startswith("sha256:") or not finite.is_hash(value[7:]):
                ctx.mark("protected_files", "PROTECTED_HASH_UNMEASURED")
            elif value[7:] != want["sha256"]:
                ctx.mark("protected_files", "PROTECTED_FILE_MISMATCH", refused=True)
            if not count(size, MAX_FILE):
                ctx.mark("protected_files", "PROTECTED_SIZE_UNMEASURED")
            elif size != want["bytes"]:
                ctx.mark("protected_files", "PROTECTED_FILE_MISMATCH", refused=True)
    ctx.findings["protected_files"]["measurements"]["required_files"] = len(expected)
    ctx.visit("protected_files")


def canonical_absolute_path(value):
    """Validate a recorded POSIX path as metadata; never resolve or open it."""
    if not text_value(value):
        return False
    path = PurePosixPath(value)
    return (path.is_absolute() and path.anchor == "/" and ".." not in path.parts
            and str(path) == value)


def owned_audit_criterion(ctx, index, raw, trace, observation):
    """v2 binds the fixed retained file to its descriptor and capture parent."""
    descriptor = ctx.fields(index.get("audit"), {"path", "sha256", "bytes", "from_byte", "origin"})
    link(ctx, {key: descriptor.get(key) for key in ("path", "sha256", "bytes")}, raw, AUDIT)
    offset = descriptor.get("from_byte")
    if type(offset) is not int:
        ctx.mark("audit_trace", "OWNED_AUDIT_OFFSET_UNMEASURED")
    elif offset != 0:
        ctx.mark("audit_trace", "OWNED_AUDIT_OFFSET_MISMATCH", refused=True)
    origin = descriptor.get("origin")
    if origin is None:
        ctx.mark("audit_trace", "OWNED_AUDIT_ORIGIN_UNMEASURED")
    elif origin != "capture_owned_directory":
        ctx.mark("audit_trace", "OWNED_AUDIT_ORIGIN_MISMATCH", refused=True)
    reference = mapping(trace.get("audit"))
    receipt_path = mapping(trace.get("receipt")).get("path")
    audit_path = reference.get("path")
    if not canonical_absolute_path(receipt_path) or not canonical_absolute_path(audit_path):
        ctx.mark("audit_trace", "OWNED_AUDIT_PATH_UNSUPPORTED")
    elif (PurePosixPath(receipt_path).name != RECEIPT
          or PurePosixPath(receipt_path).parent.name != index.get("capture_id")
          or audit_path != str(PurePosixPath(receipt_path).parent / AUDIT)):
        ctx.mark("audit_trace", "OWNED_AUDIT_CAPTURE_PATH_MISMATCH", refused=True)
    native_audit = mapping(observation.get("audit"))
    scope = native_audit.get("scope")
    if scope is None:
        ctx.mark("audit_trace", "OWNED_AUDIT_SCOPE_UNMEASURED")
    elif scope != "exact capture-owned audit retained before full capture.finish":
        ctx.mark("audit_trace", "OWNED_AUDIT_SCOPE_MISMATCH", refused=True)


def audit_criteria(ctx, raw, observation, trace, receipt, effect, criteria):
    # Known tool-scope violations remain visible even when the audit is absent.
    observed_tools = mapping(effect.get("executed_tools"))
    if any(isinstance(name, str) and count(n) and n > 0 and name not in criteria["allowed_executed_tools"]
           for name, n in observed_tools.items()):
        ctx.mark("executed_tool_scope", "DISALLOWED_TOOL_EXECUTED", refused=True)
    if not isinstance(raw, bytes):
        ctx.mark("audit_trace", "AUDIT_BYTES_UNMEASURED")
        ctx.mark("executed_tool_scope", "TOOL_TRACE_UNMEASURED")
        return
    if len(raw) > MAX_FILE:
        ctx.mark("audit_trace", "AUDIT_SIZE_LIMIT")
        ctx.mark("executed_tool_scope", "TOOL_TRACE_UNMEASURED")
        return
    native_audit = ctx.fields(observation.get("audit"), {"path", "bytes", "sha256", "utf8", "scope"})
    if not count(native_audit.get("bytes"), MAX_FILE) or not prefixed_hash(native_audit.get("sha256")):
        ctx.mark("audit_trace", "AUDIT_DESCRIPTOR_UNMEASURED")
    elif native_audit["bytes"] != len(raw) or native_audit["sha256"] != digest(raw):
        ctx.mark("audit_trace", "AUDIT_BYTES_MISMATCH", refused=True)
    try:
        if native_audit["utf8"].encode("utf-8", errors="strict") != raw:
            ctx.mark("audit_trace", "AUDIT_CONTENT_MISMATCH", refused=True)
    except (KeyError, AttributeError, UnicodeError):
        ctx.mark("audit_trace", "AUDIT_CONTENT_UNMEASURED")
    reference = ctx.fields(trace.get("audit"), {"path", "from_byte", "records_read", "slice_unbounded"})
    ctx.equal("audit_trace", [reference.get("path"), native_audit.get("path")], "AUDIT_PATH")
    if type(reference.get("from_byte")) is not int or reference.get("from_byte") != 0 or reference.get("slice_unbounded") is not False:
        ctx.mark("audit_trace", "AUDIT_SLICE_UNSUPPORTED_OR_UNBOUNDED")
    try:
        text = raw.decode("utf-8", errors="strict")
        if ctx.profile_name == V2_PROFILE:
            # The producer requires a complete LF-terminated snapshot and uses
            # Rust str::lines (LF or CRLF), without discarding blank records.
            if not raw.endswith(b"\n"):
                raise ValueError()
            lines = [line.removesuffix("\r") for line in text.split("\n")[:-1]]
            if any(not line.strip() for line in lines):
                raise ValueError()
        else:
            lines = [line for line in text.splitlines() if line.strip()]
        if not 0 < len(lines) <= MAX_ITEMS:
            raise ValueError()
        records = [load_json(line) for line in lines]
        if any(not isinstance(record, dict) for record in records):
            raise ValueError()
    except (ValueError, TypeError, UnicodeError, RecursionError, support.Failure):
        ctx.mark("audit_trace", "AUDIT_RECORDS_INVALID")
        ctx.mark("executed_tool_scope", "TOOL_TRACE_UNMEASURED")
        return
    if not count(reference.get("records_read")):
        ctx.mark("audit_trace", "AUDIT_RECORD_COUNT_UNMEASURED")
    elif reference["records_read"] != len(records):
        ctx.mark("audit_trace", "AUDIT_RECORD_COUNT_MISMATCH", refused=True)
    decisions, results = {}, {}
    order = []
    for record in records:
        if type(record.get("version")) is not int or record.get("version") != 2:
            ctx.mark("audit_trace", "AUDIT_VERSION_UNSUPPORTED")
        phase = record.get("phase")
        # Preserve known effect violations before malformed IDs or duplicate
        # records stop correlation. An incomplete join cannot erase a write.
        if phase == "result":
            if count(record.get("bytes_written"), 2**64 - 1) and record["bytes_written"] > 0:
                ctx.mark("executed_tool_scope", "OBSERVED_BYTES_WRITTEN", refused=True)
            if (record.get("outcome") in ("success", "tool_error", "hook_error")
                    and text_value(record.get("tool"), 128)
                    and record["tool"] not in criteria["allowed_executed_tools"]):
                ctx.mark("executed_tool_scope", "DISALLOWED_TOOL_EXECUTED", refused=True)
        if phase == "run":
            ctx.fields(record, {"fields", "kind", "phase", "ts", "version"})
            if record.get("kind") != "dispatch":
                ctx.mark("audit_trace", "AUDIT_RUN_KIND_UNSUPPORTED")
            fields = ctx.fields(record.get("fields"), {"model", "prompt_utf16", "system_prompt_utf16", "turn"})
            if (not text_value(fields.get("model"), 128) or not count(fields.get("prompt_utf16"), MAX_FILE)
                    or not count(fields.get("system_prompt_utf16"), MAX_FILE)
                    or not count(fields.get("turn")) or fields.get("turn") == 0):
                ctx.mark("audit_trace", "AUDIT_DISPATCH_FIELDS_UNSUPPORTED")
            continue
        if phase not in ("decision", "result"):
            ctx.mark("audit_trace", "AUDIT_PHASE_UNSUPPORTED")
            continue
        allowed = ({"decision", "input_hash", "invocation_id", "layer", "phase", "reason_hash", "tool", "ts", "version"}
                   if phase == "decision" else {"bytes_written", "invocation_id", "outcome", "output_hash", "phase", "tool", "ts", "version"})
        ctx.fields(record, allowed)
        identity, tool = record.get("invocation_id"), record.get("tool")
        if not count(identity, 2**64 - 1) or identity == 0 or not text_value(tool, 128):
            ctx.mark("audit_trace", "AUDIT_INVOCATION_UNMEASURED")
            continue
        target = decisions if phase == "decision" else results
        if identity in target:
            ctx.mark("audit_trace", "AUDIT_INVOCATION_DUPLICATE")
            continue
        target[identity] = record
        if phase == "decision":
            if (record.get("decision") not in ("Allowed", "Denied")
                    or not text_value(record.get("layer"), 128)
                    or record.get("decision") == "Allowed" and record.get("layer") != "cascade"
                    or record.get("decision") == "Allowed" and record.get("reason_hash") is not None
                    or record.get("decision") == "Denied" and record.get("reason_hash") is None
                    or not isinstance(record.get("input_hash"), str) or not SHORT_HASH.fullmatch(record["input_hash"])
                    or record.get("reason_hash") is not None and (not isinstance(record["reason_hash"], str)
                                                                 or not SHORT_HASH.fullmatch(record["reason_hash"]))):
                ctx.mark("audit_trace", "AUDIT_DECISION_UNSUPPORTED")
            order.append(identity)
        else:
            if identity not in decisions:
                ctx.mark("audit_trace", "AUDIT_RESULT_BEFORE_DECISION")
            outcome, output_hash = record.get("outcome"), record.get("output_hash")
            if outcome not in ("success", "tool_error", "hook_error", "cancelled", "denied", "hook_aborted"):
                ctx.mark("audit_trace", "AUDIT_OUTCOME_UNSUPPORTED")
            elif (outcome in ("success", "hook_error") and
                  (not isinstance(output_hash, str) or not SHORT_HASH.fullmatch(output_hash))
                  or outcome in ("tool_error", "cancelled", "denied", "hook_aborted") and output_hash is not None):
                ctx.mark("audit_trace", "AUDIT_OUTPUT_HASH_UNMEASURED_OR_INCONSISTENT")
            if record.get("bytes_written") is not None and not count(record["bytes_written"], 2**64 - 1):
                ctx.mark("audit_trace", "AUDIT_WRITE_COUNT_UNSUPPORTED")
    if set(results) - set(decisions):
        ctx.mark("audit_trace", "AUDIT_RESULT_WITHOUT_DECISION")
    steps, successful, denied = [], [], 0
    allowlist = mapping(trace.get("contract")).get("allowlist")
    valid_allowlist = (isinstance(allowlist, list) and len(allowlist) <= MAX_ITEMS
                       and all(text_value(x, 128) for x in allowlist)
                       and len(set(allowlist)) == len(allowlist))
    if not valid_allowlist:
        ctx.mark("audit_trace", "TRACE_ALLOWLIST_UNMEASURED")
        allowlist = []
    for number, identity in enumerate(order, 1):
        decision, result = decisions[identity], results.get(identity)
        tool = decision["tool"]
        if (ctx.profile_name == V2_PROFILE and valid_allowlist
                and decision.get("decision") == "Allowed" and tool not in allowlist):
            ctx.mark("audit_trace", "ALLOWED_TOOL_OUTSIDE_DECLARED_POLICY", refused=True)
        if result is not None and result.get("tool") != tool:
            ctx.mark("audit_trace", "AUDIT_TOOL_PAIR_MISMATCH", refused=True)
        if decision.get("decision") == "Allowed" and result is not None and result.get("outcome") == "success":
            successful.append(tool)
        elif decision.get("decision") == "Denied" and result is not None and result.get("outcome") == "denied":
            denied += 1
        else:
            ctx.mark("executed_tool_scope", "TOOL_ATTEMPT_UNACCOUNTED_OR_FAILED")
        steps.append({"seq": number, "invocation_id": identity, "tool": tool,
                      "decision": decision.get("decision"), "layer": decision.get("layer"),
                      "outcome": result.get("outcome") if result is not None else None,
                      "input_hash": decision.get("input_hash"),
                      "output_hash": result.get("output_hash") if result is not None else None,
                      "admitted_by_contract": tool in allowlist})
    claimed_steps = trace.get("steps")
    if not isinstance(claimed_steps, list) or len(claimed_steps) > MAX_ITEMS:
        ctx.mark("audit_trace", "TRACE_STEPS_UNMEASURED")
    else:
        for step in claimed_steps:
            ctx.fields(step, STEP_KEYS)
        compared_steps, compared_claims = steps, claimed_steps
        if not valid_allowlist:
            ctx.mark("audit_trace", "CONTRACT_MEMBERSHIP_UNMEASURED")
            compared_steps = [{key: value for key, value in step.items() if key != "admitted_by_contract"}
                              for step in steps]
            compared_claims = [{key: value for key, value in mapping(step).items() if key != "admitted_by_contract"}
                               for step in claimed_steps]
        if not same(compared_steps, compared_claims):
            ctx.mark("audit_trace", "TRACE_STEPS_MISMATCH", refused=True)
    totals = {"executed": len(successful), "attempted": len(decisions), "denied": denied}
    receipt_totals = ctx.fields(receipt.get("tool_calls"), totals)
    trace_totals = mapping(trace.get("outcome"))
    for key, expected in totals.items():
        if not count(receipt_totals.get(key)) or not count(trace_totals.get(key)):
            ctx.mark("executed_tool_scope", "TOOL_COUNTS_UNMEASURED")
        elif receipt_totals[key] != expected or trace_totals[key] != expected:
            ctx.mark("executed_tool_scope", "TOOL_COUNTS_UNRECONCILED")
    if len(decisions) != len(successful) + denied or not successful:
        ctx.mark("executed_tool_scope", "TOOL_TRACE_INCOMPLETE")
    if not same(effect.get("executed_tools"), dict(Counter(successful))):
        ctx.mark("executed_tool_scope", "EFFECT_TOOL_SUMMARY_MISMATCH")
    if effect.get("writes") != [tool for tool in successful if tool in ("write", "edit")]:
        ctx.mark("executed_tool_scope", "EFFECT_WRITE_SUMMARY_MISMATCH")
    names = sorted(set(successful))
    witness = ctx.fields(trace.get("capability_witness"), {"driver_set", "agrees"})
    if ctx.profile_name == V2_PROFILE and witness.get("agrees") is False:
        ctx.mark("audit_trace", "CAPABILITY_WITNESS_DISAGREED", refused=True)
    if trace.get("capability_set") != names or witness.get("driver_set") != names or witness.get("agrees") is not True:
        ctx.mark("audit_trace", "CAPABILITY_WITNESS_UNRECONCILED")
    ctx.findings["executed_tool_scope"]["measurements"]["successful_executions"] = len(successful)
    if ctx.findings["audit_trace"]["refusals"] or ctx.findings["audit_trace"]["unknown"]:
        ctx.mark("executed_tool_scope", "AUDIT_TRACE_UNCONFIRMED")
    ctx.visit("audit_trace", "executed_tool_scope")


def assess_capture(native_report, manifest_raw, artifacts, audit_bytes, criteria, *, artifact_states=None,
                   profile=PROFILE):
    """Pure finite assessment. None/absent files default to known missing.

    Use artifact_states[name]='unreadable' for an attempted read that could not
    establish absence. For v1, missing external audit bytes leave it unmeasured.
    The explicit v2 profile requires audit.jsonl in artifacts and audit_bytes=None.
    """
    if not isinstance(profile, str) or profile not in PROFILES:
        ctx = Assessment()
        ctx.mark("input_profile", "READER_PROFILE_UNSUPPORTED")
        return ctx.finish()
    ctx = Assessment(profile)
    try:
        criteria = finite.validate_criteria(criteria)
    except finite.InputError as error:
        ctx.report["input_failure"] = error.code
        ctx.mark("input_profile", "CRITERIA_INVALID")
        return ctx.finish()
    try:
        raw = actual_artifacts(ctx, artifacts, artifact_states)
        if profile == V2_PROFILE:
            if audit_bytes is not None:
                ctx.mark("input_profile", "EXTERNAL_AUDIT_NOT_SUPPORTED")
            audit_bytes = raw[AUDIT]
        # The independent byte oracle must survive malformed companion evidence.
        output_bytes_criterion(ctx, raw[ANSWER], criteria)
        index, receipt, trace = (parse_object(ctx, raw[name]) for name in (INDEX, RECEIPT, TRACE))
        try:
            observation = native_observation(ctx, native_report, manifest_raw, index, raw, criteria)
        except (ValueError, TypeError, KeyError, AttributeError, UnicodeError, RecursionError, OverflowError):
            ctx.mark("input_profile", "NATIVE_REPORT_UNREADABLE_OR_UNSUPPORTED")
            ctx.mark("retention_observation", "CAPTURE_OBSERVATION_UNMEASURED")
            observation = {}
        # Independent observations are assessed even if another part is absent.
        output_criterion(ctx, raw[ANSWER], index, observation)
        protected_criterion(ctx, observation, criteria)
        effect = capture_join(ctx, index, receipt, trace, observation, raw)
        measured_effect(ctx, effect, criteria)
        if profile == V2_PROFILE:
            owned_audit_criterion(ctx, index, audit_bytes, trace, observation)
        audit_criteria(ctx, audit_bytes, observation, trace, receipt, effect, criteria)
    except (ValueError, TypeError, KeyError, AttributeError, UnicodeError, RecursionError, OverflowError):
        ctx.report["input_failure"] = "INPUT_UNREADABLE_OR_UNSUPPORTED"
        ctx.mark("input_profile", "INPUT_UNREADABLE_OR_UNSUPPORTED")
    return ctx.finish()


def capture_read_flags():
    """Require platform support before opening any CLI input."""
    support.require(hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_NONBLOCK"),
                    "INPUT_PLATFORM_UNSUPPORTED", "platform")
    return os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW


def read_capture_file(path):
    """Fixed selected filenames only; do not follow artifact symlinks.

    The caller controls the stable parent. This does not claim protection from
    hostile concurrent ancestor replacement.
    """
    flags = capture_read_flags()
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb") as handle:
        support.require(stat.S_ISREG(os.fstat(handle.fileno()).st_mode), "NONREGULAR_INPUT", "input")
        raw = handle.read(MAX_FILE + 1)
    support.require(len(raw) <= MAX_FILE, "INPUT_SIZE_LIMIT", "input")
    return raw


def main(argv=None):
    parser = finite.ArgumentParser(description=__doc__)
    parser.add_argument("--native-report", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--capture-dir", required=True, type=Path)
    parser.add_argument("--profile", choices=tuple(PROFILES), default=PROFILE)
    parser.add_argument("--audit-file", type=Path,
                        help="required external audit for v1; prohibited for the capture-owned v2 profile")
    parser.add_argument("--criteria", required=True, type=Path)
    initial = Assessment()
    initial.mark("input_profile", "INPUTS_NOT_ASSESSED")
    report = initial.finish()
    try:
        args = parser.parse_args(argv)
        initial = Assessment(args.profile)
        initial.mark("input_profile", "INPUTS_NOT_ASSESSED")
        report = initial.finish()
        if args.profile == PROFILE and args.audit_file is None:
            raise finite.InputError("EXTERNAL_AUDIT_REQUIRED_FOR_V1")
        if args.profile == V2_PROFILE and args.audit_file is not None:
            raise finite.InputError("EXTERNAL_AUDIT_NOT_SUPPORTED")
        capture_read_flags()
        criteria_raw = support.read_bounded(args.criteria, MAX_FILE)
        criteria = load_json(criteria_raw)
        report_raw, manifest_raw, native, input_failures = None, None, {}, []
        # An unreadable companion report cannot erase an independently wrong
        # answer or the native refusal retained in other readable artifacts.
        try:
            report_raw = support.read_bounded(args.native_report, MAX_REPORT)
            native = load_json(report_raw)
        except (OSError, ValueError, TypeError, RecursionError, OverflowError, support.Failure):
            input_failures.append("NATIVE_REPORT_UNREADABLE_OR_INVALID")
        try:
            manifest_raw = support.read_bounded(args.manifest, MAX_FILE)
        except (OSError, support.Failure):
            input_failures.append("MANIFEST_UNREADABLE")
        artifacts, states = {}, {}
        for name in PROFILES[args.profile]["required_files"]:
            try:
                artifacts[name], states[name] = read_capture_file(args.capture_dir / name), "read"
            except FileNotFoundError:
                artifacts[name], states[name] = None, "missing"
            except (OSError, support.Failure):
                artifacts[name], states[name] = None, "unreadable"
        audit = None
        if args.profile == PROFILE:
            try:
                audit = read_capture_file(args.audit_file)
            except (OSError, support.Failure):
                pass
        report = assess_capture(native, manifest_raw, artifacts, audit, criteria,
                                artifact_states=states, profile=args.profile)
        if input_failures:
            report["input_failures"] = input_failures
        retained_audit = artifacts.get(AUDIT) if args.profile == V2_PROFILE else audit
        report["inputs"] = {"native_report_sha256": sha(report_raw) if report_raw is not None else None,
                            "manifest_sha256": sha(manifest_raw) if manifest_raw is not None else None,
                            "criteria_sha256": sha(criteria_raw),
                            "audit_sha256": sha(retained_audit) if retained_audit is not None else None}
    except (finite.InputError, support.Failure) as error:
        report["input_failure"] = error.code
        report["status"] = "unmeasured"
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        report["input_failure"] = "INPUT_UNREADABLE_OR_INVALID"
        report["status"] = "unmeasured"
    print(json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False))
    return {"satisfied": 0, "refused": 2, "unmeasured": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
