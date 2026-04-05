#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import parse_idea_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Recombine markdown idea bullets into hybrid concepts.")
    parser.add_argument("path", help="Markdown file with bullet ideas or seeds.")
    args = parser.parse_args()

    records = parse_idea_records(Path(args.path))
    print("# Recombined Concepts\n")
    if len(records) < 2:
        print("- Need at least two substantive items to recombine.")
        print("- Fill the idea or signal fields before running this step.")
        return

    count = 0
    for left_index, left in enumerate(records):
        for right in records[left_index + 1 :]:
            if count >= 8:
                return
            print(f"- recombination-id: R{count + 1}")
            print(f"  source-a: {left['id']} :: {left['idea']}")
            print(f"  source-b: {right['id']} :: {right['idea']}")
            print("  fusion-prompt: What product or workflow exists only if both sources stay true at once?")
            print("  tradeoff: What new tension appears because of this fusion?")
            count += 1


if __name__ == "__main__":
    main()
