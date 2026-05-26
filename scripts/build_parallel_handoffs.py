#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
AGENT_DIR = ROOT_DIR / "agents"


def read_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def summarize(text: str, limit: int = 5) -> list[str]:
    bullets: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("- "):
            bullets.append(stripped[2:])
        if len(bullets) >= limit:
            break
    return bullets


def section(agent_text: str, tag: str) -> list[str]:
    pattern = rf"<{tag}>\n(.*?)\n</{tag}>"
    match = re.search(pattern, agent_text, flags=re.DOTALL)
    if not match:
        return []
    return [line.strip("- ").strip() for line in match.group(1).strip().splitlines() if line.strip()]


def handoff_header(pass_info: dict[str, object], brief_path: Path, ideas_path: Path, tradeoffs_path: Path) -> list[str]:
    stage = pass_info["stage"]
    agent = pass_info["agent"]
    reason = pass_info["reason"]
    input_slice = pass_info["input_slice"]
    return [
        f"## {agent}",
        f"- stage: {stage}",
        f"- why-selected: {reason}",
        f"- handoff-slice: {input_slice}",
        "- files-to-read:",
        f"  - {brief_path.name}",
        f"  - {ideas_path.name}",
        f"  - {tradeoffs_path.name}",
    ]


def build_handoff(
    pass_info: dict[str, object],
    brief_path: Path,
    ideas_path: Path,
    tradeoffs_path: Path,
    notes_dir: Path,
    brief_text: str,
    ideas_text: str,
    tradeoffs_text: str,
) -> list[str]:
    agent_name = str(pass_info["agent"])
    agent_path = AGENT_DIR / f"{agent_name}.md"
    agent_text = read_text(agent_path) if agent_path.exists() else ""
    lines = handoff_header(pass_info, brief_path, ideas_path, tradeoffs_path)

    task_lines = section(agent_text, "task")
    output_lines = section(agent_text, "output")
    guardrail_lines = section(agent_text, "guardrails")
    brief_summary = summarize(brief_text, limit=4)
    idea_summary = summarize(ideas_text, limit=4)
    tradeoff_summary = summarize(tradeoffs_text, limit=3)
    write_target = notes_dir / f"{pass_info['stage']}-{agent_name}.md"

    lines.append("- task:")
    if task_lines:
        lines.extend(f"  - {line}" for line in task_lines)
    else:
        lines.append("  - Use the selected stage as an independent second pass.")

    lines.extend(
        [
            "- compact-context:",
            "  - brief-summary:",
        ]
    )
    if brief_summary:
        lines.extend(f"    - {line}" for line in brief_summary)
    else:
        lines.append("    - No brief bullets captured.")

    lines.append("  - idea-sample:")
    if idea_summary:
        lines.extend(f"    - {line}" for line in idea_summary)
    else:
        lines.append("    - No idea bullets captured.")

    lines.append("  - tradeoff-sample:")
    if tradeoff_summary:
        lines.extend(f"    - {line}" for line in tradeoff_summary)
    else:
        lines.append("    - No tradeoff bullets captured.")

    lines.append("- output-contract:")
    if output_lines:
        lines.extend(f"  - {line}" for line in output_lines)
    else:
        lines.append("  - Return only the smallest useful second-pass notes.")

    lines.append("- guardrails:")
    if guardrail_lines:
        lines.extend(f"  - {line}" for line in guardrail_lines)
    else:
        lines.append("  - Keep the pass bounded and orthogonal.")

    lines.append("- merge-boundary:")

    if pass_info["stage"] in {"structure", "explore"}:
        lines.append("  - Merge only after the deterministic clustering step.")
    elif pass_info["stage"] == "pressure":
        lines.append("  - Merge only into the contradiction or tradeoff layer.")
    else:
        lines.append("  - Merge only during final synthesis, not earlier.")

    lines.extend(
        [
            "- write-target:",
            f"  - {write_target.as_posix()}",
            "- output-wrapper:",
            "  - # Parallel Pass Notes",
            f"  - - agent: {agent_name}",
            f"  - - stage: {pass_info['stage']}",
            "  - - merge-boundary: <keep the value above>",
            "  - ## Findings",
            "  - - <bounded findings only>",
            "  - ## Keep",
            "  - - <what should survive into the next merge boundary>",
            "  - ## Risks",
            "  - - <what could contaminate the merge if applied too early>",
            "- spawn-guidance:",
            "  - Only spawn this pass when the user explicitly asks for parallel, multiple viewpoints, or bounded second opinions.",
            "  - Do not fork the full conversation if a compact handoff is enough.",
            "",
        ]
    )
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description="Render compact sub-agent handoffs from a parallel plan.")
    parser.add_argument("--plan", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--ideas", required=True)
    parser.add_argument("--tradeoff-seeds", required=True)
    parser.add_argument("--notes-dir", required=True)
    args = parser.parse_args()

    plan_path = Path(args.plan)
    brief_path = Path(args.brief)
    ideas_path = Path(args.ideas)
    tradeoffs_path = Path(args.tradeoff_seeds)
    notes_dir = Path(args.notes_dir)

    plan = read_json(plan_path)
    brief_text = read_text(brief_path)
    ideas_text = read_text(ideas_path)
    tradeoffs_text = read_text(tradeoffs_path)
    passes: list[dict[str, object]] = plan.get("passes", [])  # type: ignore[assignment]

    print("# Parallel Agent Handoffs")
    print()
    print(f"- selected-mode: {plan.get('selected_mode', 'off')}")
    print("- rule: deterministic core stays authoritative")
    print("- rule: spawn only the selected passes and only when the user explicitly asks for parallel or second opinions")
    print()

    if not passes:
        print("## No Bounded Parallel Passes")
        print("- The planner kept this run single-threaded.")
        return 0

    for pass_info in passes:
        for line in build_handoff(pass_info, brief_path, ideas_path, tradeoffs_path, notes_dir, brief_text, ideas_text, tradeoffs_text):
            print(line)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
