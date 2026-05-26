#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_ROOT = PLUGIN_ROOT / "tests" / "fixtures"
AXIS_SCRIPT = PLUGIN_ROOT / "skills/problem-axis-decomposer/scripts/build_axis_map.py"
CLUSTER_SCRIPT = PLUGIN_ROOT / "skills/idea-clusterer/scripts/cluster_markdown_ideas.py"
SPECIFICITY_SCRIPT = PLUGIN_ROOT / "skills/specificity-distiller/scripts/extract_specificity.py"
TRADEOFF_SCRIPT = PLUGIN_ROOT / "skills/triz-tradeoff-finder/scripts/build_tradeoff_canvas.py"
SYNTHESIS_SCRIPT = PLUGIN_ROOT / "skills/compound-synthesis/scripts/render_compound_packet.py"
PYTHON = sys.executable


@dataclass(frozen=True)
class Scenario:
    name: str
    budget_packet_words_max: int = 45
    require_axis_delta: bool = True


SCENARIOS = (
    Scenario("weekly-review", budget_packet_words_max=45, require_axis_delta=True),
    Scenario("solo-founder", budget_packet_words_max=45, require_axis_delta=False),
)


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUTF8"] = "1"
    normalized = [PYTHON, *command[1:]] if command and command[0] == "python3" else command
    return subprocess.run(normalized, capture_output=True, encoding="utf-8", check=False, env=env)


def extract_budget_packet(output: str) -> list[str]:
    capture = False
    lines: list[str] = []
    for line in output.splitlines():
        if line.strip() == "## Budget Packet":
            capture = True
            continue
        if capture and line.startswith("## "):
            break
        if capture and line.strip():
            lines.append(line.strip())
    return lines


def extract_hypothesis_count(output: str) -> int:
    return len(re.findall(r"^### Hypothesis H\d+", output, flags=re.MULTILINE))


def emit_artifacts(scenario_dir: Path, temp_dir: Path) -> dict[str, Path]:
    brief = scenario_dir / "brief.md"
    ideas = scenario_dir / "ideas.md"
    raw_tradeoffs = scenario_dir / "raw-tradeoffs.md"

    axes = temp_dir / "05-axis-map.md"
    clusters = temp_dir / "10-clusters.md"
    specificity = temp_dir / "15-specificity.md"
    tradeoffs = temp_dir / "20-tradeoffs.md"

    axes.write_text(run(["python3", "-B", str(AXIS_SCRIPT), str(brief)]).stdout, encoding="utf-8")
    clusters.write_text(run(["python3", "-B", str(CLUSTER_SCRIPT), str(ideas)]).stdout, encoding="utf-8")
    specificity.write_text(run(["python3", "-B", str(SPECIFICITY_SCRIPT), str(ideas)]).stdout, encoding="utf-8")
    tradeoffs.write_text(run(["python3", "-B", str(TRADEOFF_SCRIPT), str(raw_tradeoffs)]).stdout, encoding="utf-8")

    return {
        "brief": brief,
        "axes": axes,
        "clusters": clusters,
        "specificity": specificity,
        "tradeoffs": tradeoffs,
    }


def validate_scenario(scenario: Scenario) -> tuple[bool, list[str]]:
    scenario_dir = FIXTURES_ROOT / scenario.name
    failures: list[str] = []

    with tempfile.TemporaryDirectory() as temp_dir_name:
        temp_dir = Path(temp_dir_name)
        artifacts = emit_artifacts(scenario_dir, temp_dir)

        structured = run(
            [
                "python3",
                "-B",
                str(SYNTHESIS_SCRIPT),
                "--brief",
                str(artifacts["brief"]),
                "--axes",
                str(artifacts["axes"]),
                "--clusters",
                str(artifacts["clusters"]),
                "--tradeoffs",
                str(artifacts["tradeoffs"]),
                "--specificity",
                str(artifacts["specificity"]),
                "--budget",
                "medium",
            ]
        )
        rough = run(
            [
                "python3",
                "-B",
                str(SYNTHESIS_SCRIPT),
                "--brief",
                str(artifacts["brief"]),
                "--clusters",
                str(artifacts["clusters"]),
                "--tradeoffs",
                str(artifacts["tradeoffs"]),
                "--budget",
                "low",
            ]
        )

        if structured.returncode != 0:
            failures.append(f"structured synthesis failed: {structured.stderr.strip()}")
        if rough.returncode != 0:
            failures.append(f"rough synthesis failed: {rough.stderr.strip()}")
        if failures:
            return False, failures

        if extract_hypothesis_count(structured.stdout) < 1:
            failures.append("structured pass did not emit any hypotheses")
        if "- failure-signal-1:" not in structured.stdout:
            failures.append("structured pass missed failure-signal-1")
        if "- cheap-test:" not in structured.stdout:
            failures.append("structured pass missed cheap-test")
        if scenario.require_axis_delta and "- axis-pressure:" not in structured.stdout:
            failures.append("structured pass did not expose axis pressure")

        budget_lines = extract_budget_packet(rough.stdout)
        if not budget_lines:
            failures.append("rough pass missed the budget packet")
        else:
            budget_words = sum(len(line.split()) for line in budget_lines)
            if budget_words > scenario.budget_packet_words_max:
                failures.append(
                    f"rough budget packet too large: {budget_words} words > {scenario.budget_packet_words_max}"
                )

        if scenario.require_axis_delta:
            structured_failure = "\n".join(line for line in structured.stdout.splitlines() if "failure-signal" in line)
            rough_failure = "\n".join(line for line in rough.stdout.splitlines() if "failure-signal" in line)
            if structured_failure == rough_failure:
                failures.append("axis-enabled structured pass did not change the failure surface")

    return not failures, failures


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the compound ideation skill bundle on canned scenarios.")
    parser.add_argument("--scenario", default="all", help="Scenario name or 'all'.")
    args = parser.parse_args()

    selected = [scenario for scenario in SCENARIOS if args.scenario in ("all", scenario.name)]
    if not selected:
        raise SystemExit(f"Unknown scenario: {args.scenario}")

    overall_ok = True
    for scenario in selected:
        ok, failures = validate_scenario(scenario)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {scenario.name}")
        for failure in failures:
            print(f"  - {failure}")
        overall_ok = overall_ok and ok

    if not overall_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
