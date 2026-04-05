#!/usr/bin/env python3
import argparse
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import (
    EXPECTED_BRIEF_SECTIONS,
    ensure_substantive_lines,
    parse_markdown_sections,
    substantive_section_lines,
)

KEEP_HINTS = (
    "constraint",
    "anti-goal",
    "tradeoff",
    "metric",
    "evidence",
    "must",
    "cannot",
    "should not",
)


def classify(line: str) -> str:
    lower = line.lower()
    if any(hint in lower for hint in KEEP_HINTS) or re.search(r"\d", line):
        return "keep"
    if len(line.split()) > 18 or lower.startswith(("we believe", "it would be nice", "the goal is to")):
        return "tighten"
    return "neutral"


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a markdown context file for compression opportunities.")
    parser.add_argument("path", help="Markdown file to inspect.")
    args = parser.parse_args()

    lines = ensure_substantive_lines(args.path, "context lines", min_count=1)
    keep, tighten = [], []

    for line in lines:
        label = classify(line)
        if label == "keep":
            keep.append(line)
        elif label == "tighten":
            tighten.append(line)

    print("# Context Optimization Report\n")
    print(f"- lines: {len(lines)}")
    print(f"- keep: {len(keep)}")
    print(f"- tighten: {len(tighten)}")

    print("\n## Keep")
    for line in keep[:12]:
        print(f"- {line}")

    print("\n## Tighten")
    for line in tighten[:12]:
        print(f"- {line}")

    missing = []
    sections = parse_markdown_sections(args.path)
    expected_sections_present = bool(set(sections) & EXPECTED_BRIEF_SECTIONS)
    if expected_sections_present:
        for field in sorted(EXPECTED_BRIEF_SECTIONS):
            if not substantive_section_lines(args.path, field):
                missing.append(field)
    else:
        seen = " ".join(lines).lower()
        for field in ("goal", "audience", "constraint", "anti-goal", "tradeoff", "evaluation"):
            if field not in seen:
                missing.append(field)

    print("\n## Missing")
    for field in missing:
        print(f"- Add an explicit {field} line.")

    print("\n## Next Loop Prompt")
    print("- Rewrite the file so every section changes a downstream decision.")


if __name__ == "__main__":
    main()
