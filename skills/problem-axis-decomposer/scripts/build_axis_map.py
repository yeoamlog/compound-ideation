#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import ensure_substantive_lines

AXES = {
    "actor": ["novice", "expert", "operator", "manager", "audience"],
    "moment": ["before", "during", "after", "recovery", "recurrence"],
    "resource": ["time", "budget", "data", "attention", "trust"],
    "confidence": ["low-signal", "mixed-signal", "high-signal"],
    "surface": ["note", "chat", "dashboard", "ritual", "report"],
    "social-layer": ["solo", "pair", "team", "public"],
    "control": ["manual", "assisted", "automated", "autonomous"],
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an orthogonal axis map from a markdown brief.")
    parser.add_argument("path", help="Path to the brief markdown file.")
    args = parser.parse_args()

    text = "\n".join(ensure_substantive_lines(args.path, "brief lines", min_count=1)).lower()
    print("# Problem Axis Map\n")
    for axis, values in AXES.items():
        print(f"## {axis}")
        print(f"- why: explore how the problem changes across the {axis} dimension")
        matched = [value for value in values if value in text]
        chosen = matched if matched else values[:4]
        print(f"- values: {', '.join(chosen)}")
        print(f"- prompt: What changes if we move the problem across the {axis} values above?")
        print()

    print("## Ignored Dimension Prompt")
    print("- Which axis is least represented in the current brief, and what search space does that hide?")


if __name__ == "__main__":
    main()
