#!/usr/bin/env python3
"""Count declared roadmap deliverables without folding component evidence into gates."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
STAGES = tuple(f"R{number}" for number in range(5))
ROLLUPS = ("R1.2", "R1.3")
STATUSES = ("ACCEPTED", "ACTIVE", "READY", "BLOCKED", "PLANNED")
IDENTIFIER = re.compile(r"R\d+(?:\.\d+[a-z]?)*\Z")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
CHECKBOX = re.compile(r"^\s*-\s*\[([^\]]*)\]\s+(R\d[^\s:]*)\s*:\s*(.*)$")
MAX_BYTES = 1024 * 1024


class RoadmapError(ValueError):
    """A declared ID or status cannot be counted unambiguously."""


def parse_items(text):
    items = {}
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if marker:
            delimiter, suffix = marker.groups()
            if fence is None:
                fence = delimiter
            elif delimiter[0] == fence[0] and len(delimiter) >= len(fence) and not suffix.strip():
                fence = None
            continue
        if fence is not None:
            continue
        identity = status = status_text = None
        if line.lstrip().startswith("|"):
            fields = [field.strip() for field in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            if fields and re.match(r"R\d", fields[0]):
                if len(fields) != 4:
                    raise RoadmapError(f"roadmap row at line {number} must have four columns")
                identity, status_text = fields[0], fields[2]
                match = re.match(r"(ACCEPTED|ACTIVE|READY|BLOCKED|PLANNED)\b", status_text)
                if not match:
                    raise RoadmapError(f"unsupported status at line {number}")
                status = match[1]
        else:
            match = CHECKBOX.match(line)
            if match:
                checked, identity, _description = match.groups()
                if checked not in (" ", "x", "X"):
                    raise RoadmapError(f"unsupported checkbox at line {number}")
                status = "ACCEPTED" if checked.lower() == "x" else "PLANNED"
                status_text = f"[{checked}]"
        if identity is None:
            continue
        if not IDENTIFIER.fullmatch(identity):
            raise RoadmapError(f"invalid roadmap ID at line {number}")
        if identity in items:
            raise RoadmapError(f"duplicate roadmap ID {identity} at lines {items[identity]['line']} and {number}")
        if identity.split(".", 1)[0] not in STAGES:
            raise RoadmapError(f"unsupported stage for {identity}")
        items[identity] = {"id": identity, "status": status, "status_text": status_text, "line": number}
    if fence is not None:
        raise RoadmapError("unclosed code fence")
    return items


def group(items):
    counts = Counter(item["status"] for item in items)
    done = [item["id"] for item in items if item["status"] == "ACCEPTED"]
    remaining = [item["id"] for item in items if item["status"] != "ACCEPTED"]
    return {"total": len(items), "done": len(done), "remaining": len(remaining),
            "by_status": {status: counts[status] for status in STATUSES},
            "done_ids": done, "remaining_ids": remaining}


def count_roadmap(text):
    items = parse_items(text)
    missing = [identity for identity in (*STAGES, *ROLLUPS) if identity not in items]
    if missing:
        raise RoadmapError("missing stage or aggregate rows: " + ", ".join(missing))
    work = [item for identity, item in items.items() if identity not in (*STAGES, *ROLLUPS)]
    return {
        "version": 1,
        "counting_rule": {
            "unit": "explicit deliverable ID, counted once",
            "done": "declared ACCEPTED status or checked checkbox only",
            "excluded_stage_rows": list(STAGES),
            "excluded_aggregate_rows": list(ROLLUPS),
            "independent_obligations": ["R1.4", "R1.2c", "R1.2c.1"],
            "limits": "Counts do not weight effort, infer stage acceptance or turn component evidence into an accepted task.",
        },
        "work_items": group(work),
        "by_stage": {stage: group([item for item in work if item["id"].split(".", 1)[0] == stage])
                     for stage in STAGES},
        "stages": group([items[identity] for identity in STAGES]),
        "aggregate_rows": [items[identity] for identity in ROLLUPS],
        "items": list(items.values()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roadmap", type=Path, default=ROOT / "ROADMAP.md")
    parser.add_argument("--json", action="store_true", help="emit exact counts, IDs, statuses and source hash")
    args = parser.parse_args(argv)
    try:
        with args.roadmap.open("rb") as source:
            raw = source.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise RoadmapError("roadmap exceeds the 1 MiB input limit")
        report = count_roadmap(raw.decode("utf-8", errors="strict"))
        report["source"] = {"file": args.roadmap.name, "bytes": len(raw),
                            "sha256": hashlib.sha256(raw).hexdigest()}
    except (OSError, UnicodeError, RoadmapError) as error:
        print(json.dumps({"status": "invalid", "error": str(error)}, sort_keys=True))
        return 2
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True))
    else:
        work, stages = report["work_items"], report["stages"]
        print(f"PASS: {work['total']} work items; {work['done']} done; {work['remaining']} remaining.")
        print(f"Stages: {stages['done']} done; {stages['remaining']} remaining; {stages['total']} total.")
        print("Excluded aggregate rows: " + ", ".join(ROLLUPS) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
