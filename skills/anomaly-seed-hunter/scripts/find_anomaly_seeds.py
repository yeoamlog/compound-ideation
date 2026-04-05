#!/usr/bin/env python3
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import ensure_substantive_lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Harvest anomaly seeds from a markdown context file.")
    parser.add_argument("path", help="Path to the markdown or text file.")
    args = parser.parse_args()

    lines = ensure_substantive_lines(args.path, "context lines", min_count=1)
    freq = Counter()
    for line in lines:
        for token in re.findall(r"[A-Za-z0-9-]{4,}", line.lower()):
            freq[token] += 1

    print("# Anomaly Seeds\n")
    emitted = 0
    for line in lines:
        tokens = re.findall(r"[A-Za-z0-9-]{4,}", line)
        rare = [token for token in tokens if freq[token.lower()] == 1]
        odd = bool(re.search(r"\d|[A-Z]{2,}", line))
        if rare or odd:
            emitted += 1
            print(f"- signal: {line}")
            if rare:
                print(f"  rare-terms: {', '.join(rare[:5])}")
            print("  hypothesis: Why does this low-frequency detail exist?")
            print("  seed-prompt: Generate an idea that makes this edge case a first-class design input.")

    if emitted == 0:
        print("- No strong anomaly seeds found from lexical heuristics.")
        print("- Try adding interview quotes, lived examples, logs, or edge-case notes to the context packet.")


if __name__ == "__main__":
    main()
