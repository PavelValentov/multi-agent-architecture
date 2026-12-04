#!/usr/bin/env python3
"""Archive observations without publishing an exact transient host value.

Every original file remains unchanged in --source. Original files containing
the byte-exact host value are withheld; separately named public-derived text
views replace only that value. The index retains original and derived byte
counts/digests and occurrence counts. Receipts and verifier verdicts are never
rewritten or normalized. This helper does not remeasure, validate admission,
or change source/application files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--host-source-relative", required=True)
    parser.add_argument("--host-sha256", required=True)
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    destination = args.destination.resolve()
    relative = Path(args.host_source_relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("host metadata source must be repository relative")
    if (destination == source or source in destination.parents
            or destination in source.parents or destination.exists()):
        raise ValueError("destination must be new and separate from source")
    if not re.fullmatch(r"[0-9a-f]{64}", args.host_sha256):
        raise ValueError("an exact host SHA256 is required")
    metadata = (source / relative).read_bytes()
    candidates = set(re.findall(rb'"host"\s*:\s*"([^"\\\r\n]+)"', metadata))
    matches = [value for value in candidates if sha(value) == args.host_sha256]
    if len(matches) != 1:
        raise ValueError("metadata does not contain the exact fingerprinted host")
    host = matches[0]
    replacement = b"<transient-host-omitted>"
    if host == replacement:
        raise ValueError("host is already the disclosure marker")
    originals = sorted(source.rglob("*"))
    if any(path.is_symlink() for path in originals):
        raise ValueError("observation contains a symlink; explicit archival review required")
    files = [path for path in originals if path.is_file()]
    if any(not stat.S_ISREG(path.lstat().st_mode) for path in files):
        raise ValueError("observation contains a nonregular file")
    destination.mkdir(parents=True)
    entries, derived = [], []
    for original in files:
        rel = original.relative_to(source)
        raw = original.read_bytes()
        count = raw.count(host)
        entry = {"original_path": str(original), "original_relative_path": rel.as_posix(),
                 "bytes": len(raw), "sha256": sha(raw),
                 "mode": oct(stat.S_IMODE(original.stat().st_mode))}
        if count:
            view_rel = rel.with_name(rel.stem + ".public-derived.txt")
            view = destination / view_rel
            view.parent.mkdir(parents=True, exist_ok=True)
            transformed = raw.replace(host, replacement)
            with view.open("xb") as stream:
                stream.write(transformed)
            entry.update(retention="withheld_transient_host", retained_path=None,
                         public_derived_ref=view_rel.as_posix(), redaction_occurrences=count)
            derived.append({"path": view_rel.as_posix(), "bytes": len(transformed),
                            "sha256": sha(transformed), "original_path": str(original),
                            "original_sha256": sha(raw), "redaction_occurrences": count,
                            "classification": "disclosure-filtered derived view; not a raw stream or receipt",
                            "transformation": "replace only the byte-exact fingerprinted transient host value with <transient-host-omitted>"})
        else:
            retained = destination / rel
            retained.parent.mkdir(parents=True, exist_ok=True)
            if retained.exists():
                raise ValueError("derived/public path collision")
            shutil.copy2(original, retained)
            if retained.read_bytes() != raw:
                raise ValueError("raw archive byte mismatch")
            entry.update(retention="raw_exact", retained_path=rel.as_posix(), original_byte_match=True)
        entries.append(entry)
    index = {
        "schema": "RetainedProfileArtifactIndex/v2",
        "original_root": str(source), "original_file_count": len(files),
        "original_bytes": sum(entry["bytes"] for entry in entries),
        "raw_files_retained": sum(entry["retention"] == "raw_exact" for entry in entries),
        "raw_bytes_retained": sum(entry["bytes"] for entry in entries if entry["retention"] == "raw_exact"),
        "originals_withheld_from_public_copy": len(derived), "public_derived_views": derived,
        "host_value_sha256": args.host_sha256,
        "redaction_occurrences": sum(row["redaction_occurrences"] for row in derived),
        "entries": entries, "reproducible_checkout_omissions": [],
        "original_observation_unchanged": True,
        "disclosure_rule": "Full original evidence remains at original_root. Withheld originals keep their original size/digest; public-derived views are separately identified and do not replace original stream/receipt digests.",
    }
    (destination / "artifact-index.json").write_text(json.dumps(index, indent=2) + "\n")
    print(json.dumps({key: index[key] for key in ("original_file_count", "original_bytes",
          "raw_files_retained", "originals_withheld_from_public_copy", "redaction_occurrences",
          "host_value_sha256")}))


if __name__ == "__main__":
    main()
