#!/usr/bin/env python3
"""Lint a business & UX specification Markdown file for vagueness, code leaks, visual gate, and LOCKED readiness.

Usage:
    python3 lint_spec.py <spec_markdown_file> [--strict]

Checks:
1. Flags vague quantifiers (Chinese and English) not accompanied by an explicit [UNKNOWN] tag.
2. Flags leaked source-code file:line citations (e.g., Foo.ets:123, Bar.ts:45) so the spec stays pure business/UX.
3. In --strict mode (or when Status is LOCKED):
   - Fails if any [TBD] tags remain.
   - Visual Gate: if the file has a Visual/UX section, fails if [NEEDS_SCREENSHOT] or
     placeholder text remains, or if neither an embedded Markdown image (![...](...))
     nor an explicit [VISUAL_SKIPPED] waiver is present.
   - Coverage Gate: if the file is a Feature Map / Audit Tracker, fails if any domain
     row is still PENDING or DRAFT.
"""

import re
import sys
from pathlib import Path


VAGUE_PATTERNS = [
    r"(?:大约|大概|约\s*\d+|左右|若干|一些|部分情况)",
    r"(?:临界区域|屏幕阈值|各自(?:的)?取值范围|适当(?:调整|距离))",
    r"\b(?:approx(?:imately)?|roughly|around\s+\d+|about\s+\d+|some\s+cases|varies|critical\s+zone|threshold)\b",
]

CODE_LEAK_RE = re.compile(
    r"\b[\w\-/]+\.(?:ets|ts|tsx|js|jsx|vue|dart|swift|kt|java|py|cpp|h|m|mm|cs|go|rs):\d+\b"
)
TBD_RE = re.compile(r"`?\[TBD\]`?")
NEEDS_SHOT_RE = re.compile(
    r"(?:`?\[NEEDS_SCREENSHOT\]`?|pending user screenshot|待补充截图|无截图资产|需后续截图补充)",
    re.IGNORECASE,
)
VISUAL_SKIP_RE = re.compile(r"`?\[VISUAL_SKIPPED\]`?")
MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
VISUAL_HEADING_RE = re.compile(
    r"^#{1,4}\s+.*(?:Visual\s*UX|Annotated\s*Visual|视觉|UX\s*规格|Required\s*Screenshots)",
    re.IGNORECASE,
)
TRACKER_HEADING_RE = re.compile(
    r"^#{1,4}\s+.*(?:Audit\s*Tracker|Domain\s*Audit|Module\s*Audit)",
    re.IGNORECASE,
)
PENDING_ROW_RE = re.compile(r"\|\s*`?(?:PENDING|DRAFT)`?\s*\|")


def lint_file(path: Path, strict: bool = False) -> list[str]:
    if not path.exists():
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(2)

    lines = path.read_text(encoding="utf-8").splitlines()
    issues: list[str] = []
    in_code_block = False
    is_locked = False
    has_visual_section = False
    has_embedded_image = False
    has_visual_skip = False
    in_tracker_section = False

    for lineno, raw in enumerate(lines, start=1):
        line = raw.strip()
        if line.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue

        if re.search(r"Status.*`?LOCKED`?", line, re.IGNORECASE):
            is_locked = True

        if line.startswith("#"):
            if VISUAL_HEADING_RE.search(line):
                has_visual_section = True
            in_tracker_section = bool(TRACKER_HEADING_RE.search(line))

        if MD_IMAGE_RE.search(line):
            has_embedded_image = True
        if VISUAL_SKIP_RE.search(line):
            has_visual_skip = True

        # 1. Check vague quantifiers unless explicitly tagged [UNKNOWN]
        if not line.startswith("#") and "[UNKNOWN]" not in line:
            for pat in VAGUE_PATTERNS:
                m = re.search(pat, line, re.IGNORECASE)
                if m:
                    issues.append(
                        f"L{lineno}: Vague term '{m.group(0)}' without exact constant or [UNKNOWN] tag."
                    )
                    break

        # 2. Check leaked source-code file:line citations
        leak = CODE_LEAK_RE.search(line)
        if leak:
            issues.append(
                f"L{lineno}: Source-code reference '{leak.group(0)}' leaked into business spec; rewrite in pure business/UX terms."
            )

        # 3. Audit tracker completeness in strict mode
        if strict and in_tracker_section and line.startswith("|") and PENDING_ROW_RE.search(line):
            issues.append(
                f"L{lineno}: Incomplete domain row (PENDING/DRAFT) in audit tracker; finish all in-scope domains before declaring completion."
            )

        # 4. Strict / LOCKED checks
        if strict or is_locked:
            if TBD_RE.search(line):
                issues.append(f"L{lineno}: Unresolved [TBD] tag found in LOCKED/strict spec.")
            if NEEDS_SHOT_RE.search(line):
                issues.append(
                    f"L{lineno}: Missing screenshot placeholder found; request screenshots and run annotate_screenshot.py (or record [VISUAL_SKIPPED] after user confirmation)."
                )

    # 5. Visual Gate check at document level in strict/LOCKED mode
    if (strict or is_locked) and has_visual_section and not has_embedded_image and not has_visual_skip:
        issues.append(
            "Visual Gate: UI/Visual section has no embedded annotated screenshot (![...](...)) and no explicit [VISUAL_SKIPPED] waiver."
        )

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
