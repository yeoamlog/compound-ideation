#!/usr/bin/env python3
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import parse_idea_records


def score_line(line: str, frequencies: Counter[str]) -> tuple[int, list[str]]:
    signals = []
    score = 0

    if re.search(r"\d", line):
        score += 2
        signals.append("number")
    if re.search(r"\b[A-Z]{2,}\b", line):
        score += 2
        signals.append("acronym")
    if re.search(r"\b(before|after|during|weekly|daily|midnight|launch)\b", line.lower()):
        score += 1
        signals.append("timing")
    if re.search(r"\b(manager|founder|operator|student|teacher|analyst|parent)\b", line.lower()):
        score += 1
        signals.append("actor")

    rare_words = []
    for word in re.findall(r"[A-Za-z0-9-]{4,}", line):
        if frequencies[word.lower()] == 1:
            rare_words.append(word)
    if rare_words:
        score += min(3, len(rare_words))
        signals.append("rare-terms")

    return score, signals


def main() -> None:
    parser = argparse.ArgumentParser(description="Score idea bullets for idiosyncratic detail.")
    parser.add_argument("path", help="Markdown file with bullet ideas.")
    args = parser.parse_args()

    records = parse_idea_records(Path(args.path))
    if not records:
        raise SystemExit(
            f"No substantive ideas found in {args.path}. "
            "Fill the idea fields before scoring specificity."
        )
    texts = []
    for record in records:
        text = str(record["idea"])
        if record.get("why_now"):
            text = f"{text} {record['why_now']}"
        texts.append(text)
    words = Counter(re.findall(r"[A-Za-z0-9-]{4,}", " ".join(texts).lower()))

    print("# Specificity Report\n")
    ranked = []
    for record in records:
        text = str(record["idea"])
        support = str(record.get("why_now") or "")
        scored_text = f"{text} {support}".strip()
        score, signals = score_line(scored_text, words)
        ranked.append((score, record, signals))

    for index, (score, record, signals) in enumerate(
        sorted(ranked, key=lambda item: (item[0], str(item[1]["id"])), reverse=True),
        start=1,
    ):
        signal_text = ", ".join(signals) if signals else "generic"
        support = f" | support={record['why_now']}" if record.get("why_now") else ""
        print(
            f"- S{index} | idea={record['id']} | score={score} | signals={signal_text} "
            f"| text={record['idea']}{support}"
        )

    print("\n## Sharpen Next")
    for score, record, _signals in sorted(ranked, key=lambda item: (item[0], str(item[1]["id"]))):
        if score <= 2:
            print(f"- {record['id']} :: Add actor, timing, or hard constraint to: {record['idea']}")


if __name__ == "__main__":
    main()
