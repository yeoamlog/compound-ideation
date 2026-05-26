#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path


def parse_note(path: Path) -> dict[str, object]:
    stage = "unknown"
    agent = path.stem
    merge_boundary = "unknown"
    findings: list[str] = []
    keep: list[str] = []
    risks: list[str] = []
    current_section = ""

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("- agent:"):
            agent = line.split(":", 1)[1].strip()
        elif line.startswith("- stage:"):
            stage = line.split(":", 1)[1].strip()
        elif line.startswith("- merge-boundary:"):
            merge_boundary = line.split(":", 1)[1].strip()
        elif line == "## Findings":
            current_section = "findings"
        elif line == "## Keep":
            current_section = "keep"
        elif line == "## Risks":
            current_section = "risks"
        elif line.startswith("- "):
            if current_section == "findings":
                findings.append(line[2:])
            elif current_section == "keep":
                keep.append(line[2:])
            elif current_section == "risks":
                risks.append(line[2:])

    return {
        "path": path,
        "agent": agent,
        "stage": stage,
        "merge_boundary": merge_boundary,
        "findings": findings,
        "keep": keep,
        "risks": risks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Merge bounded parallel note files into one integration view.")
    parser.add_argument("--notes-dir", required=True)
    args = parser.parse_args()

    notes_dir = Path(args.notes_dir)
    note_paths = sorted(notes_dir.glob("*.md"))

    print("# Parallel Merge View")
    print()
    print(f"- notes-dir: {notes_dir}")

    if not note_paths:
        print("- status: no parallel note files found")
        print()
        print("## Next Action")
        print("- Keep the run single-threaded, or let selected sub-agents write notes into this directory first.")
        return 0

    parsed = [parse_note(path) for path in note_paths]
    stages = ("structure", "explore", "pressure", "decide", "unknown")

    for stage in stages:
        stage_notes = [note for note in parsed if note["stage"] == stage]
        if not stage_notes:
            continue
        print()
        print(f"## {stage.title()} Merge")
        for note in stage_notes:
            print(f"### {note['agent']}")
            print(f"- source: {Path(note['path']).name}")
            print(f"- merge-boundary: {note['merge_boundary']}")
            if note["findings"]:
                print("- findings:")
                for item in note["findings"]:
                    print(f"  - {item}")
            if note["keep"]:
                print("- keep:")
                for item in note["keep"]:
                    print(f"  - {item}")
            if note["risks"]:
                print("- risks:")
                for item in note["risks"]:
                    print(f"  - {item}")

    print()
    print("## Merge Rule")
    print("- Pull structure and explore notes forward only after clustering is stable.")
    print("- Pull pressure notes only into the contradiction/tradeoff layer.")
    print("- Pull decide notes only into the final synthesis step.")
    print("- If two passes disagree, preserve the disagreement instead of flattening it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
