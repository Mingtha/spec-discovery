#!/usr/bin/env python3
"""Lint a module specification Markdown file for vagueness, missing tags, and LOCKED readiness.

Usage:
    python3 lint_spec.py <spec_markdown_file> [--strict]

Checks:
1. Flags vague quantifiers (Chinese and English) not accompanied by an explicit [UNKNOWN] tag.
2. Checks table rows under contract/visual/concurrency/hack sections for confidence tags.
3. In --strict mode (or when Status is LOCKED), fails if any [TBD] tags remain.
"""

import re
import sys
from pathlib import Path


VAGUE_PATTERNS = [
    r"(?:大约|大概|约\s*\d+|左右|若干|一些|部分情况)",
    r"(?:临界区域|屏幕阈值|各自(?:的)?取值范围|适当(?:调整|距离))",
    r"\b(?:approx(?:imately)?|roughly|around\s+\d+|about\s+\d+|some\s+cases|varies|critical\s+zone|threshold)\b",
]

CONFIDENCE_RE = re.compile(r"`?\[(CONFIRMED|INFERRED|UNKNOWN)\]`?")
DECISION_RE = re.compile(r"`?\[(KEEP|FIX|DROP|TBD)\]`?")
TBD_RE = re.compile(r"`?\[TBD\]`?")


def is_table_separator(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") and all(c in "|-: " for c in stripped)


def lint_file(path: Path, strict: bool = False) -> list[str]:
    if not path.exists():
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(2)

    lines = path.read_text(encoding="utf-8").splitlines()
    issues: list[str] = []
    in_code_block = False
    is_locked = False
    confidence_col_index: int | None = None

    for lineno, raw in enumerate(lines, start=1):
        line = raw.strip()
        if line.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue

        if re.search(r"Status.*`?LOCKED`?", line, re.IGNORECASE):
            is_locked = True

        # Check vague quantifiers unless explicitly tagged [UNKNOWN]
        if not line.startswith("#") and "[UNKNOWN]" not in line:
            for pat in VAGUE_PATTERNS:
                m = re.search(pat, line, re.IGNORECASE)
                if m:
                    issues.append(
                        f"L{lineno}: Vague term '{m.group(0)}' without exact constant or [UNKNOWN] tag."
                    )
                    break

        # Track tables that declare a Confidence column
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if is_table_separator(line):
                continue
            header_lower = [c.lower() for c in cells]
            if "confidence" in header_lower:
                confidence_col_index = header_lower.index("confidence")
                continue
            if confidence_col_index is not None:
                if confidence_col_index < len(cells) and not CONFIDENCE_RE.search(cells[confidence_col_index]):
                    issues.append(
                        f"L{lineno}: Table row missing valid Confidence tag ([CONFIRMED]/[INFERRED]/[UNKNOWN])."
                    )
        else:
            confidence_col_index = None

        # Strict / LOCKED check for unresolved [TBD]
        if (strict or is_locked) and TBD_RE.search(line):
            issues.append(f"L{lineno}: Unresolved [TBD] tag found in LOCKED/strict spec.")

    return issues


def main() -> None:
    args = sys.argv[1:]
    if not args or len(args) > 2:
        print("Usage: python3 lint_spec.py <spec_markdown_file> [--strict]", file=sys.stderr)
        sys.exit(2)

    strict = "--strict" in args
    file_args = [a for a in args if not a.startswith("--")]
    if len(file_args) != 1:
        print("Error: specify exactly one Markdown spec file.", file=sys.stderr)
        sys.exit(2)

    spec_path = Path(file_args[0])
    issues = lint_file(spec_path, strict=strict)
    if issues:
        print(f"FAIL ({len(issues)} issue(s)) in {spec_path}:")
        for item in issues:
            print(f"  - {item}")
        sys.exit(1)

    print(f"PASS: {spec_path} passed spec lint checks.")


if __name__ == "__main__":
    main()
