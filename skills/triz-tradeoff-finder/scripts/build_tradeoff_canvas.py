#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import is_placeholder_text, is_substantive_text


def pattern_hint(improve: str, worsen: str) -> str:
    text = f"{improve} {worsen}".lower()
    if "speed" in text or "time" in text:
        return "prior action, segmentation"
    if "accuracy" in text or "trust" in text:
        return "feedback, intermediary"
    if "cost" in text or "budget" in text:
        return "local quality, cheap short-living objects"
    if "complexity" in text or "simplicity" in text:
        return "nested doll, parameter change"
    return "separate by time, space, or condition"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a markdown tradeoff canvas from contradiction bullets.")
    parser.add_argument("path", help="Markdown file with contradiction bullets.")
    args = parser.parse_args()

    rows = []
    next_id = 1
    for raw_line in Path(args.path).read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line.startswith("- "):
            continue
        payload = line[2:].strip()
        if is_placeholder_text(payload):
            continue
        parts = [part.strip() for part in payload.split("|")]
        if len(parts) < 3:
            continue
        tradeoff_id = f"T{next_id}"
        if parts[0].upper().startswith("T") and parts[0][1:].isdigit():
            tradeoff_id = parts[0]
            parts = parts[1:]
        improve, worsen, why = parts[:3]
        metric = parts[3] if len(parts) > 3 else ""
        if not all(is_substantive_text(part) for part in (improve, worsen, why)):
            continue
        rows.append((tradeoff_id, improve, worsen, why, metric, pattern_hint(improve, worsen)))
        next_id += 1

    if not rows:
        raise SystemExit(
            f"No substantive contradictions found in {args.path}. "
            "Replace the template row with real tradeoffs first."
        )

    print("# Tradeoff Canvas\n")
    print("| ID | Improve | Worsens | Why It Matters | Metric | TRIZ Direction |")
    print("|---|---|---|---|---|---|")
    for tradeoff_id, improve, worsen, why, metric, hint in rows:
        print(f"| {tradeoff_id} | {improve} | {worsen} | {why} | {metric} | {hint} |")


if __name__ == "__main__":
    main()
