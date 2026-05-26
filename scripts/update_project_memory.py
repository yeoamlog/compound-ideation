#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class Survivor:
    label: str
    idea_ref: str
    tradeoff_ref: str
    specificity_ref: str
    concept: str
    hypothesis: str
    cheap_test: str
    failure_signal: str
    strongest_objection: str

    def to_markdown_lines(self) -> list[str]:
        return [
            f"### {self.label}",
            f"- concept: {self.concept}",
            f"- hypothesis: {self.hypothesis}",
            f"- cheap-test: {self.cheap_test}",
            f"- failure-signal: {self.failure_signal}",
            f"- strongest-objection: {self.strongest_objection}",
            f"- idea-ref: {self.idea_ref}",
            f"- tradeoff-ref: {self.tradeoff_ref}",
            f"- specificity-ref: {self.specificity_ref}",
        ]

    def to_json(self) -> dict[str, str]:
        return {
            "label": self.label,
            "idea_ref": self.idea_ref,
            "tradeoff_ref": self.tradeoff_ref,
            "specificity_ref": self.specificity_ref,
            "concept": self.concept,
            "hypothesis": self.hypothesis,
            "cheap_test": self.cheap_test,
            "failure_signal": self.failure_signal,
            "strongest_objection": self.strongest_objection,
        }


def first_bullet_from_section(text: str, heading: str) -> str:
    active = False
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("## "):
            active = line[3:].strip() == heading
            continue
        if active and line.startswith("- "):
            return line[2:].strip()
    return ""


def parse_packet_sections(packet_text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for raw_line in packet_text.splitlines():
        if raw_line.startswith("## "):
            current = raw_line[3:].strip()
            sections[current] = []
            continue
        if current is not None:
            sections[current].append(raw_line)
    return sections


def parse_key_value_lines(lines: list[str]) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for raw_line in lines:
        line = raw_line.strip()
        if not line.startswith("- "):
            continue
        body = line[2:]
        if ": " not in body:
            continue
        key, value = body.split(": ", 1)
        parsed[key.strip()] = value.strip()
    return parsed


def parse_survivors(lines: list[str]) -> list[Survivor]:
    survivors: list[Survivor] = []
    label = ""
    fields: dict[str, str] = {}

    def flush() -> None:
        nonlocal label, fields
        if not label:
            return
        survivors.append(
            Survivor(
                label=label,
                idea_ref=fields.get("idea-ref", ""),
                tradeoff_ref=fields.get("tradeoff-ref", ""),
                specificity_ref=fields.get("specificity-ref", ""),
                concept=fields.get("concept", ""),
                hypothesis=fields.get("hypothesis", ""),
                cheap_test=fields.get("cheap-test", ""),
                failure_signal=fields.get("failure-signal", ""),
                strongest_objection=fields.get("strongest-objection", ""),
            )
        )
        label = ""
        fields = {}

    for raw_line in lines:
        if raw_line.startswith("### "):
            flush()
            label = raw_line[4:].strip()
            continue
        line = raw_line.strip()
        if label and line.startswith("- ") and ": " in line[2:]:
            key, value = line[2:].split(": ", 1)
            fields[key.strip()] = value.strip()
    flush()
    return survivors


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def distilled_frame(brief_text: str, framed_problem: dict[str, str]) -> str:
    goal = first_bullet_from_section(brief_text, "Goal")
    if not goal:
        goal = framed_problem.get("Goal", "")
    audience = first_bullet_from_section(brief_text, "Audience")
    if not audience:
        audience = framed_problem.get("Audience", "")
    if audience:
        return f"{goal} Audience focus: {audience}"
    return goal


def core_constraint(brief_text: str, framed_problem: dict[str, str]) -> str:
    constraint = first_bullet_from_section(brief_text, "Constraints")
    if not constraint:
        constraint = framed_problem.get("Constraints", "")
    return constraint


def write_memory(
    *,
    memory_path: Path,
    state_path: Path,
    project_slug: str,
    session_dir: Path,
    packet_path: Path,
    brief_path: Path,
    ideas_path: Path,
    tradeoff_path: Path,
) -> None:
    packet_text = packet_path.read_text(encoding="utf-8")
    brief_text = brief_path.read_text(encoding="utf-8")
    sections = parse_packet_sections(packet_text)
    decision = parse_key_value_lines(sections.get("Decision Summary", []))
    framed_problem = parse_key_value_lines(sections.get("Framed Problem", []))
    survivor_lines = sections.get("Hypotheses To Test", []) or sections.get("Hypothesis To Test", [])
    survivors = parse_survivors(survivor_lines)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    summary_lines = [
        "# Compound Ideation Project Memory",
        "",
        f"- project: {project_slug}",
        f"- last-updated: {now}",
        "- last-shape: decide",
        f"- latest-session: {session_dir}",
        f"- latest-packet: {packet_path}",
        "",
        "## Distilled Summary",
        f"- current-frame: {distilled_frame(brief_text, framed_problem)}",
        f"- core-constraint: {core_constraint(brief_text, framed_problem)}",
        f"- recommended-next-step: {decision.get('recommended-next-step', '')}",
        f"- strongest-objection: {decision.get('strongest-objection-first', '')}",
        f"- shortlist-size: {decision.get('shortlist-size', '')}",
    ]
    parallel_reflection = decision.get("parallel-reflection", "")
    if parallel_reflection:
        summary_lines.append(f"- parallel-reflection: {parallel_reflection}")

    summary_lines.extend(["", "## Survivors"])
    for survivor in survivors:
        summary_lines.extend(survivor.to_markdown_lines())
        summary_lines.append("")

    if summary_lines[-1] == "":
        summary_lines.pop()

    input_hashes = {
        "brief": sha256(brief_path),
        "ideas": sha256(ideas_path),
        "tradeoff_seeds": sha256(tradeoff_path),
        "packet": sha256(packet_path),
    }
    state = {
        "version": 1,
        "project": project_slug,
        "last_updated": now,
        "last_shape": "decide",
        "latest_session": str(session_dir),
        "latest_packet": str(packet_path),
        "summary": {
            "current_frame": distilled_frame(brief_text, framed_problem),
            "core_constraint": core_constraint(brief_text, framed_problem),
            "recommended_next_step": decision.get("recommended-next-step", ""),
            "strongest_objection": decision.get("strongest-objection-first", ""),
            "shortlist_size": decision.get("shortlist-size", ""),
            "parallel_reflection": parallel_reflection,
        },
        "survivors": [survivor.to_json() for survivor in survivors],
        "input_hashes": input_hashes,
    }

    memory_path.parent.mkdir(parents=True, exist_ok=True)
    memory_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Write/update private runtime memory for compound-ideation decide runs.")
    parser.add_argument("--runtime-root", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--session-dir", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--ideas", required=True)
    parser.add_argument("--tradeoff-seeds", required=True)
    parser.add_argument("--packet", required=True)
    parser.add_argument("--shape", default="decide")
    args = parser.parse_args()

    if args.shape != "decide":
        return 0

    runtime_root = Path(args.runtime_root).expanduser().resolve()
    project_slug = args.project.strip()
    if not project_slug:
        raise SystemExit("project slug may not be empty")

    project_root = runtime_root / "projects" / project_slug
    write_memory(
        memory_path=project_root / "memory.md",
        state_path=project_root / "state.json",
        project_slug=project_slug,
        session_dir=Path(args.session_dir).expanduser().resolve(),
        packet_path=Path(args.packet).expanduser().resolve(),
        brief_path=Path(args.brief).expanduser().resolve(),
        ideas_path=Path(args.ideas).expanduser().resolve(),
        tradeoff_path=Path(args.tradeoff_seeds).expanduser().resolve(),
    )
    print(project_root / "memory.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
