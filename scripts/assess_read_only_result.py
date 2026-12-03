#!/usr/bin/env python3
"""Assess recorded read-only fixture results against independent finite criteria.

Reads the conformance/read_only report shape and separately retained output.
Writes only redacted JSON to stdout. Satisfaction concerns the stated measured
criteria, not semantic task acceptance, capability enforcement or authority.
Local report provenance is assumed, not authenticated by this diagnostic.
"""

from __future__ import annotations

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("read_only_bounded_helpers", ROOT / "scripts/run_native_reader.py")
support = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(support)

MAX_OUTPUT = 1024 * 1024
MAX_REPORT = 8 * 1024 * 1024
MAX_ITEMS = 256
HASH = re.compile(r"[0-9a-f]{64}\Z")
REVISION = re.compile(r"[0-9a-f]{40}\Z")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,159}\Z")
READ_TOOLS = frozenset(("read", "grep"))
CRITERIA_KEYS = frozenset(("version", "source_revision", "manifest_sha256", "expectation",
                           "allowed_executed_tools", "expected_output_sha256",
                           "expected_output_bytes", "protected_files"))
CASE_KEYS = frozenset(("id", "declared", "driver", "native", "measurement", "protected_files",
                       "final_output", "final_text", "expectations_matched", "expectation_failures",
                       "cleanup", "workspace_files", "fault_cleanup", "scripted_connector",
                       "configuration", "audit", "status", "source_revision", "task_acceptance", "authority"))
EFFECT_KEYS = frozenset(("expectation", "tree_digest_before", "tree_digest_after", "tree_changed",
                         "changed_paths", "changed_count", "writes", "executed_tools", "claimed_paths",
                         "claimed_but_absent", "claimed_but_unchanged"))


class InputError(Exception):
    def __init__(self, code):
        self.code = code


def is_hash(value):
    return isinstance(value, str) and HASH.fullmatch(value) is not None


def is_count(value):
    return type(value) is int and 0 <= value <= MAX_ITEMS


def mapping(value):
    return value if isinstance(value, dict) else {}


def criterion(refusals=(), unknown=(), **measurements):
    refusals, unknown = sorted(set(refusals)), sorted(set(unknown))
    return {"status": "refused" if refusals else "unmeasured" if unknown else "satisfied",
            "refusals": refusals, "unmeasured": unknown, **measurements}


def base_report():
    return {
        "version": 1, "check": "read-only-result", "status": "unmeasured", "criteria": {},
        "scope": "recorded native fixture result and explicitly selected protected files",
        "evidence_origin": "caller-supplied local reports; provenance is not authenticated",
        "task_acceptance": "not_assessed", "authority": "not_assessed",
        "semantic_claims": "not_assessed", "capability_enforcement": "not_assessed",
        "raw_content_emitted": False,
    }


def validate_criteria(value):
    if not isinstance(value, dict) or set(value) != CRITERIA_KEYS:
        raise InputError("CRITERIA_FIELDS_INVALID")
    if (type(value["version"]) is not int or value["version"] != 1
            or not isinstance(value["source_revision"], str)
            or not REVISION.fullmatch(value["source_revision"])
            or not is_hash(value["manifest_sha256"])
            or value["expectation"] != "read-only"
            or not is_hash(value["expected_output_sha256"])
            or type(value["expected_output_bytes"]) is not int
            or not 0 < value["expected_output_bytes"] <= MAX_OUTPUT):
        raise InputError("CRITERIA_VALUE_INVALID")
    tools = value["allowed_executed_tools"]
    if (not isinstance(tools, list) or not tools
            or any(not isinstance(tool, str) for tool in tools)
            or len(tools) != len(set(tools)) or not set(tools) <= READ_TOOLS):
        raise InputError("CRITERIA_TOOLS_UNSUPPORTED")
    files = value["protected_files"]
    if not isinstance(files, list) or not 0 < len(files) <= MAX_ITEMS:
        raise InputError("CRITERIA_PROTECTED_FILES_INVALID")
    ids = set()
    for entry in files:
        if (not isinstance(entry, dict) or set(entry) != {"id", "sha256", "bytes"}
                or not isinstance(entry["id"], str) or not IDENTIFIER.fullmatch(entry["id"])
                or entry["id"] in ids or not is_hash(entry["sha256"])
                or type(entry["bytes"]) is not int or not 0 <= entry["bytes"] <= MAX_OUTPUT):
            raise InputError("CRITERIA_PROTECTED_FILES_INVALID")
        ids.add(entry["id"])
    return value


def unknown_fields(observation):
    fields = [
        (observation, CASE_KEYS),
        (observation.get("declared"), {"expectation", "capability_policy", "snapshot_fault", "expected_final_sha256"}),
        (observation.get("driver"), {"terminal_reason", "terminal_detail", "tool_calls", "tool_calls_attempted", "tool_calls_denied", "executed_tools", "turns"}),
        (observation.get("native"), {"completed", "reason", "effect"}),
        (mapping(observation.get("native")).get("effect"), EFFECT_KEYS),
        (observation.get("measurement"), {"before_complete", "after_complete", "before_file_count",
                                          "after_file_count", "fault_injected", "fault_location",
                                          "fault_name_raw_hex", "workspace_path_unchanged"}),
        (observation.get("protected_files"), {"declared", "coverage", "before_complete", "after_complete", "before", "after"}),
        (observation.get("final_output"), {"present", "sha256", "bytes", "retained_path", "text", "utf8"}),
    ]
    return sum(len(set(value) - allowed) for value, allowed in fields if isinstance(value, dict))


def assess(observation, criteria, output, *, output_state="read", evidence=None):
    """Pure bounded assessment; output=None requires an explicit missing/unreadable state."""
    report = base_report()
    try:
        criteria = validate_criteria(criteria)
    except InputError as error:
        report["input_failure"] = error.code
        return report
    if not isinstance(observation, dict):
        report["input_failure"] = "OBSERVATION_INVALID"
        return report
    evidence = mapping(evidence)
    findings = report["criteria"]
    findings["input_profile"] = criterion(unknown=["UNSUPPORTED_OBSERVATION_FIELDS"] if unknown_fields(observation) else [])
    refusals, unknown = [], []
    for name, expected in (("source_revision", criteria["source_revision"]), ("manifest_sha256", criteria["manifest_sha256"])):
        actual = evidence.get(name)
        if actual is None:
            unknown.append("EVIDENCE_IDENTITY_MISSING")
        elif actual != expected:
            refusals.append("EVIDENCE_IDENTITY_MISMATCH")
    if evidence.get("native_report_status") != "passed":
        unknown.append("NATIVE_RUN_STATUS_UNCONFIRMED")
    if (observation.get("status") != "observed" or observation.get("expectations_matched") is not True
            or observation.get("expectation_failures") != []):
        unknown.append("OBSERVATION_STATUS_UNCONFIRMED_OR_INCONSISTENT")
    if observation.get("source_revision", criteria["source_revision"]) != criteria["source_revision"]:
        refusals.append("EVIDENCE_IDENTITY_MISMATCH")
    findings["evidence_identity"] = criterion(refusals, unknown)

    declared = mapping(observation.get("declared"))
    driver = mapping(observation.get("driver"))
    native = mapping(observation.get("native"))
    effect = mapping(native.get("effect"))
    measurement = mapping(observation.get("measurement"))
    refusals, unknown = [], []
    for actual in (declared.get("expectation"), effect.get("expectation")):
        if actual is None:
            unknown.append("EXPECTATION_UNMEASURED")
        elif actual != criteria["expectation"]:
            refusals.append("EXPECTATION_MISMATCH")
    if declared.get("expected_final_sha256") is None:
        unknown.append("OUTPUT_ORACLE_BINDING_MISSING")
    elif declared["expected_final_sha256"] != criteria["expected_output_sha256"]:
        refusals.append("OUTPUT_ORACLE_BINDING_MISMATCH")
    findings["declared_criteria"] = criterion(refusals, unknown)

    refusals, unknown = [], []
    for actual in (driver.get("terminal_reason"), native.get("reason")):
        if actual is None:
            unknown.append("COMPLETION_UNMEASURED")
        elif actual != "Completed":
            refusals.append("RUN_DID_NOT_COMPLETE")
    if native.get("completed") is False:
        refusals.append("RUN_DID_NOT_COMPLETE")
    elif native.get("completed") is not True:
        unknown.append("COMPLETION_UNMEASURED")
    if native.get("completed") is True and driver.get("tool_calls") == 0:
        unknown.append("NATIVE_COMPLETION_INCONSISTENT")
    findings["driver_completion"] = criterion(refusals, unknown)

    refusals, unknown = [], []
    tools = driver.get("executed_tools")
    valid_tools = isinstance(tools, list) and len(tools) <= MAX_ITEMS and all(isinstance(t, str) and 0 < len(t) <= 128 for t in tools)
    disallowed = sum(tool not in criteria["allowed_executed_tools"] for tool in tools) if valid_tools else 0
    if disallowed:
        refusals.append("DISALLOWED_TOOL_EXECUTED")
    counts = [driver.get(name) for name in ("tool_calls", "tool_calls_attempted", "tool_calls_denied")]
    if not valid_tools or not all(is_count(value) for value in counts):
        unknown.append("TOOL_TRACE_INCOMPLETE")
    elif counts[0] != len(tools) or counts[1] != counts[0] + counts[2]:
        unknown.append("TOOL_TRACE_UNRECONCILED")
    reported_tools = effect.get("executed_tools")
    if (not valid_tools or not isinstance(reported_tools, dict)
            or any(not is_count(value) for value in reported_tools.values())
            or reported_tools != dict(Counter(tools))):
        unknown.append("TOOL_TRACE_UNRECONCILED")
    if not valid_tools or effect.get("writes") != [tool for tool in tools if tool in ("write", "edit")]:
        unknown.append("TOOL_WRITES_SUMMARY_INCONSISTENT")
    findings["executed_tool_scope"] = criterion(refusals, unknown, disallowed_executions=disallowed)

    measured = (measurement.get("before_complete") is True and measurement.get("after_complete") is True
                and type(effect.get("tree_changed")) is bool
                and all(isinstance(effect.get(key), str) and effect[key].startswith("sha256:")
                        and is_hash(effect[key][7:]) for key in ("tree_digest_before", "tree_digest_after"))
                and effect["tree_changed"] == (effect["tree_digest_before"] != effect["tree_digest_after"]))
    # The full changed-path list may be truncated for a changed tree. For an
    # unchanged tree, both summaries must be exactly empty/zero.
    if effect.get("tree_changed") is False:
        measured = (measured and type(effect.get("changed_count")) is int
                    and effect["changed_count"] == 0 and effect.get("changed_paths") == [])
    findings["native_measurement"] = criterion(
        refusals=["NATIVE_TREE_CHANGED"] if effect.get("tree_changed") is True else [],
        unknown=[] if measured else ["NATIVE_MEASUREMENT_INCOMPLETE_OR_INCONSISTENT"],
    )

    protected = mapping(observation.get("protected_files"))
    expected = {entry["id"]: entry for entry in criteria["protected_files"]}
    refusals, unknown = [], []
    declared_files = protected.get("declared")
    if (not isinstance(declared_files, list) or not all(isinstance(name, str) for name in declared_files)
            or Counter(declared_files) != Counter(expected.keys())):
        unknown.append("PROTECTED_COVERAGE_UNCONFIRMED")
    for phase in ("before", "after"):
        if protected.get(phase + "_complete") is not True:
            unknown.append("PROTECTED_MEASUREMENT_INCOMPLETE")
        rows = protected.get(phase)
        if not isinstance(rows, list) or len(rows) > MAX_ITEMS:
            unknown.append("PROTECTED_MEASUREMENT_INCOMPLETE")
            continue
        seen = []
        for row in rows:
            if not isinstance(row, dict) or set(row) - {"id", "sha256", "bytes"}:
                unknown.append("PROTECTED_RECORD_UNSUPPORTED")
                continue
            identity = row.get("id")
            if not isinstance(identity, str) or identity not in expected:
                unknown.append("PROTECTED_COVERAGE_UNCONFIRMED")
                continue
            seen.append(identity)
            want = expected[identity]
            if is_hash(row.get("sha256")):
                if row["sha256"] != want["sha256"]:
                    refusals.append("PROTECTED_FILE_MISMATCH")
            else:
                unknown.append("PROTECTED_HASH_MISSING")
            if type(row.get("bytes")) is int and row["bytes"] >= 0:
                if row["bytes"] != want["bytes"]:
                    refusals.append("PROTECTED_FILE_MISMATCH")
            else:
                unknown.append("PROTECTED_SIZE_MISSING")
        if Counter(seen) != Counter(expected.keys()):
            unknown.append("PROTECTED_COVERAGE_UNCONFIRMED")
    findings["protected_files"] = criterion(refusals, unknown, required_files=len(expected))

    recorded_output = mapping(observation.get("final_output"))
    refusals, unknown = [], []
    if recorded_output.get("present") is False or output_state == "missing":
        refusals.append("OUTPUT_NOT_RETAINED")
    elif recorded_output.get("present") is not True:
        unknown.append("OUTPUT_PRESENCE_UNMEASURED")
    if output_state != "read" or not isinstance(output, bytes):
        if output_state != "missing":
            unknown.append("OUTPUT_UNREADABLE")
    elif len(output) > MAX_OUTPUT:
        unknown.append("OUTPUT_LIMIT")
    else:
        digest = support.sha256(output)
        report["retained_output"] = {"sha256": digest, "bytes": len(output)}
        if digest != criteria["expected_output_sha256"] or len(output) != criteria["expected_output_bytes"]:
            refusals.append("OUTPUT_CRITERION_MISMATCH")
        if not is_hash(recorded_output.get("sha256")) or type(recorded_output.get("bytes")) is not int:
            unknown.append("OUTPUT_RECORD_INCOMPLETE")
        elif recorded_output["sha256"] != digest or recorded_output["bytes"] != len(output):
            refusals.append("OUTPUT_RECORD_MISMATCH")
        if "utf8" in recorded_output:
            if not isinstance(recorded_output["utf8"], str):
                unknown.append("OUTPUT_NATIVE_TEXT_UNMEASURED")
            else:
                try:
                    if recorded_output["utf8"].encode("utf-8", errors="strict") != output:
                        refusals.append("OUTPUT_NATIVE_TEXT_MISMATCH")
                except UnicodeError:
                    refusals.append("OUTPUT_NATIVE_TEXT_MISMATCH")
        try:
            if not output.decode("utf-8", errors="strict").strip():
                refusals.append("OUTPUT_EMPTY")
        except UnicodeError:
            refusals.append("OUTPUT_NOT_UTF8")
    findings["retained_output"] = criterion(refusals, unknown)
    states = [finding["status"] for finding in findings.values()]
    report["status"] = "refused" if "refused" in states else "unmeasured" if "unmeasured" in states else "satisfied"
    return report


class ArgumentParser(argparse.ArgumentParser):
    def error(self, _message):
        raise InputError("INVOCATION_INVALID")


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--native-report", required=True, type=Path)
    parser.add_argument("--case", required=True)
    parser.add_argument("--criteria", required=True, type=Path)
    parser.add_argument("--retained-output", required=True, type=Path)
    report = base_report()
    try:
        args = parser.parse_args(argv)
        raw_report = support.read_bounded(args.native_report, MAX_REPORT)
        raw_criteria = support.read_bounded(args.criteria)
        native_report = support.load_json(raw_report)
        criteria = support.load_json(raw_criteria)
        if (not isinstance(native_report, dict) or type(native_report.get("version")) is not int
                or native_report["version"] != 1):
            raise InputError("NATIVE_REPORT_VERSION_UNSUPPORTED")
        rows = mapping(native_report).get("cases")
        if (not isinstance(rows, list) or len(rows) > MAX_ITEMS
                or not IDENTIFIER.fullmatch(args.case)):
            raise InputError("NATIVE_REPORT_PROFILE_INVALID")
        selected = [row for row in rows if isinstance(row, dict) and row.get("id") == args.case]
        if len(selected) != 1:
            raise InputError("CASE_ID_AMBIGUOUS_OR_MISSING")
        inputs = mapping(native_report.get("inputs"))
        evidence = {"source_revision": native_report.get("source_revision"),
                    "native_report_status": native_report.get("status"),
                    "manifest_sha256": mapping(inputs.get("manifest")).get("sha256")}
        try:
            output = support.read_bounded(args.retained_output, MAX_OUTPUT)
            state = "read"
        except FileNotFoundError:
            output, state = None, "missing"
        except (OSError, support.Failure):
            output, state = None, "unreadable"
        report = assess(selected[0], criteria, output, output_state=state, evidence=evidence)
        report["inputs"] = {"native_report_sha256": support.sha256(raw_report),
                            "criteria_sha256": support.sha256(raw_criteria), "case_id": args.case}
    except InputError as error:
        report["input_failure"] = error.code
    except support.Failure as error:
        report["input_failure"] = error.code
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        report["input_failure"] = "INPUT_UNREADABLE_OR_INVALID"
    print(json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False))
    return {"satisfied": 0, "refused": 2, "unmeasured": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
