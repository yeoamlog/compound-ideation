#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


TRADEOFF_PLACEHOLDERS = {
    "- improve | worsens | why this matters | metric",
    "- speed of synthesis | trust in interpretation | faster summaries hide the source quote | time to next experiment",
}


def read_lines(path: Path | None) -> list[str]:
    if path is None or not path.exists():
        return []
    return path.read_text(encoding="utf-8").splitlines()


def has_meaningful_idea_content(path: Path | None) -> bool:
    for raw_line in read_lines(path):
        line = raw_line.strip()
        if line.startswith("- ID:") and line != "- ID:":
            return True
        if line.startswith("Lens:") and line != "Lens:":
            return True
        if line.startswith("Idea:") and line != "Idea:":
            return True
        if line.startswith("Why now:") and line != "Why now:":
            return True
        if line.startswith("- ") and not any(
            line.startswith(prefix)
            for prefix in (
                "- ID:",
                "- What will probably not work?",
            )
        ):
            return True
    return False


def has_meaningful_tradeoff_content(path: Path | None) -> bool:
    for raw_line in read_lines(path):
        line = raw_line.strip()
        if not line.startswith("- "):
            continue
        if line in TRADEOFF_PLACEHOLDERS:
            continue
        if "|" in line:
            return True
    return False


def infer_shape(ideas_path: Path | None, tradeoff_path: Path | None) -> tuple[str, str]:
    ideas_ready = has_meaningful_idea_content(ideas_path)
    tradeoffs_ready = has_meaningful_tradeoff_content(tradeoff_path)

    if tradeoffs_ready and ideas_ready:
        return "decide", "ideas and contradiction seeds are filled"
    if ideas_ready:
        return "explore", "ideas are filled but contradiction seeds are still thin"
    return "structure", "session is still mostly at brief framing stage"


def main() -> int:
    parser = argparse.ArgumentParser(description="Infer the next useful shape from the current session contents.")
    parser.add_argument("--ideas")
    parser.add_argument("--tradeoff-seeds")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    ideas_path = Path(args.ideas).expanduser().resolve() if args.ideas else None
    tradeoff_path = Path(args.tradeoff_seeds).expanduser().resolve() if args.tradeoff_seeds else None
    shape, reason = infer_shape(ideas_path, tradeoff_path)

    if args.json:
        print(
            json.dumps(
                {
                    "shape": shape,
                    "reason": reason,
                    "ideas_ready": has_meaningful_idea_content(ideas_path),
                    "tradeoffs_ready": has_meaningful_tradeoff_content(tradeoff_path),
                }
            )
        )
    else:
        print(shape)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
