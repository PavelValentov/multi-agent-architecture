#!/usr/bin/env python3
"""Check this repository's Markdown structure; no runtime conformance claims.

Uses the Python standard library. Does not fetch external URLs or parse Mermaid.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)$")
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$")
LINK = re.compile(r"!?\[([^\]\n]*)\]\(([^\s]+)(?:\s+\"[^\"]*\")?\)")
SOURCE = re.compile(r"S\d{2}")


def slug(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text).lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def inspect(path: Path, errors: list[str]) -> tuple[list[tuple[int, str]], set[str], int]:
    """Return non-code lines, GitHub-style heading anchors and Mermaid count."""
    prose: list[tuple[int, str]] = []
    anchors: set[str] = set()
    counts: Counter[str] = Counter()
    opening: tuple[str, int, str, int] | None = None
    body: list[str] = []
    diagrams = 0
    label = str(path.relative_to(ROOT))
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = FENCE.match(line)
        if opening:
            char, length, language, start = opening
            if match and match[1][0] == char and len(match[1]) >= length and not match[2].strip():
                if language == "mermaid":
                    diagrams += 1
                    content = "\n".join(body)
                    if not content.strip():
                        errors.append(f"{label}:{start}: empty Mermaid block")
                    if "%%{init" in content or re.search(r"<br\b|^\s*click\s", content, re.M | re.I):
                        errors.append(f"{label}:{start}: unsupported Mermaid directive/HTML")
                opening = None
                body = []
            else:
                body.append(line)
            continue
        if match:
            opening = (match[1][0], len(match[1]), match[2].strip().lower(), number)
            continue
        prose.append((number, line))
        if heading := HEADING.match(line):
            base = slug(heading[1])
            suffix = counts[base]
            counts[base] += 1
            anchors.add(f"{base}-{suffix}" if suffix else base)
    if opening:
        errors.append(f"{label}:{opening[3]}: unclosed code fence")
    return prose, anchors, diagrams


def main() -> int:
    errors: list[str] = []
    paths = sorted(p for p in ROOT.rglob("*.md") if not any(
        part.startswith(".") or part in {"node_modules", "origin"}
        for part in p.relative_to(ROOT).parts
    ))
    parsed = {p: inspect(p, errors) for p in paths}
    checked = 0
    for path, (prose, _, _) in parsed.items():
        for number, line in prose:
            # Inline examples are not links in the rendered document.
            line = re.sub(r"`+[^`]*`+", "", line)
            for match in LINK.finditer(line):
                label, destination = match.groups()
                destination = destination.strip("<>")
                url = urlsplit(destination)
                if url.scheme or url.netloc:
                    continue
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
                location = f"{path.relative_to(ROOT)}:{number}"
                if not target.is_relative_to(ROOT):
                    errors.append(f"{location}: link escapes repository: {destination}")
                    continue
                checked += 1
                if not target.exists():
                    errors.append(f"{location}: missing target: {destination}")
                    continue
                if url.fragment and target.suffix == ".md":
                    anchors = parsed.get(target, ([], set(), 0))[1]
                    if unquote(url.fragment) not in anchors:
                        errors.append(f"{location}: missing anchor: {destination}")
                if SOURCE.fullmatch(label):
                    if target != ROOT / "docs/EVIDENCE.md" or url.fragment != label.lower():
                        errors.append(f"{location}: source reference points outside its register entry")
    if errors:
        print("Documentation checks failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    diagrams = sum(value[2] for value in parsed.values())
    print(f"PASS: {len(paths)} Markdown files, {checked} local links, {diagrams} Mermaid blocks")
    print("Scope: links, headings, source references, fences and basic diagram hygiene only.")
    print("Not checked: external freshness, Mermaid syntax/rendering, runtime behavior or deployment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
