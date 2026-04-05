#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import ensure_substantive_lines

PATTERNS = {
    "must": "What if this does not need to be mandatory?",
    "cannot": "What if this restriction is local, not global?",
    "always": "When should the opposite happen instead?",
    "never": "In what narrow case should this become allowed?",
    "should": "What if this is optional or user-tunable?",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract and invert assumptions from a markdown brief.")
    parser.add_argument("path", help="Path to the markdown brief.")
    args = parser.parse_args()

    lines = ensure_substantive_lines(args.path, "assumptions", min_count=1)
    print("# Assumption Inversions\n")
    found = 0
    for line in lines:
        lower = line.lower()
        for trigger, prompt in PATTERNS.items():
            if trigger in lower:
                found += 1
                print(f"- assumption: {line}")
                print(f"  inversion: {prompt}")
                print(f"  idea-prompt: Generate three ideas if '{line}' is only conditionally true.")
                break

    if found == 0:
        print("- No explicit assumption markers found.")
        print("- Try rewriting the brief with concrete constraints, defaults, or forbidden moves first.")


if __name__ == "__main__":
    main()
