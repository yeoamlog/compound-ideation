from __future__ import annotations

import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

from path_helpers import BASH, PYTHON, UTF8, bash_path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
PLANNER_SCRIPT = PLUGIN_ROOT / "scripts" / "plan_parallel_mode.py"
MERGE_SCRIPT = PLUGIN_ROOT / "scripts" / "merge_parallel_notes.py"
RUN_LOOP_SCRIPT = PLUGIN_ROOT / "scripts" / "run-loop.sh"


def write(path: Path, content: str) -> Path:
    path.write_text(textwrap.dedent(content).strip() + "\n", encoding=UTF8)
    return path


def run_command(command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, encoding=UTF8, check=False, cwd=cwd)


class ParallelModeTests(unittest.TestCase):
    def test_planner_stays_off_for_compact_request(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Pick one small experiment for a solo founder.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Idea: Keep the quote visible.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Seeds

                - speed | trust | summaries hide the source quote | time to next action
                """,
            )

            result = run_command(
                [
                    PYTHON,
                    str(PLANNER_SCRIPT),
                    "--brief",
                    str(brief),
                    "--ideas",
                    str(ideas),
                    "--tradeoff-seeds",
                    str(tradeoffs),
                    "--parallel",
                    "auto",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("- mode-selected: off", result.stdout)
            self.assertIn("## Selected Parallel Passes", result.stdout)
            self.assertIn("- none", result.stdout)

    def test_planner_selects_bounded_passes_for_dense_request(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn a messy research note pile into a trustworthy weekly decision ritual.

                ## Audience
                - Product leads
                - Operators
                - Reviewers
                - Founders

                ## Constraints
                - Must fit inside one weekly review.
                - Must preserve trust in the recommendation.
                - Must not erase the source quote.

                ## Evidence
                - Research notes, transcripts, and quotes already exist.
                - The team keeps asking why decisions are still fuzzy.
                - Multiple stakeholders read the same packet differently.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Idea: Keep the original quote beside each recommendation.
                - ID: I2
                  Idea: Flag the refusal sentence before review.
                - ID: I3
                  Idea: Split insights by actor and moment.
                - ID: I4
                  Idea: Generate one experiment hook per contradiction.
                - ID: I5
                  Idea: Preserve one weird outlier instead of smoothing it away.
                - ID: I6
                  Idea: Compare operator load against trust gain.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Seeds

                - speed of synthesis | trust in interpretation | summaries hide source quotes | time to next action
                - novelty of experiment | operator confidence | strange ideas feel less defensible | experiment adoption
                - stronger warnings | false positives | early alerts can distract the team | share of useful flags
                """,
            )

            result = run_command(
                [
                    PYTHON,
                    str(PLANNER_SCRIPT),
                    "--brief",
                    str(brief),
                    "--ideas",
                    str(ideas),
                    "--tradeoff-seeds",
                    str(tradeoffs),
                    "--parallel",
                    "auto",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertRegex(result.stdout, r"- mode-selected: (light|medium|high)")
            self.assertIn("axis-mapper", result.stdout)
            self.assertIn("tradeoff-analyst", result.stdout)
            self.assertIn("Merge Rule", result.stdout)

    def test_run_loop_emits_parallel_plan_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn a messy research note pile into a trustworthy weekly decision ritual.

                ## Audience
                - Product leads
                - Operators
                - Reviewers

                ## Constraints
                - Must fit inside one weekly review.
                - Must preserve source trust.

                ## Evidence
                - Research notes and transcripts already exist.
                - The team keeps asking why decisions are still fuzzy.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Idea: Keep the original quote beside each recommendation.
                - ID: I2
                  Idea: Flag the refusal sentence before review.
                - ID: I3
                  Idea: Split insights by actor and moment.
                - ID: I4
                  Idea: Generate one experiment hook per contradiction.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Seeds

                - speed of synthesis | trust in interpretation | summaries hide source quotes | time to next action
                - novelty of experiment | operator confidence | strange ideas feel less defensible | experiment adoption
                """,
            )
            out_dir = temp / "out"

            result = run_command(
                [
                    *BASH,
                    bash_path(RUN_LOOP_SCRIPT),
                    "--brief",
                    bash_path(brief),
                    "--ideas",
                    bash_path(ideas),
                    "--tradeoff-seeds",
                    bash_path(tradeoffs),
                    "--out-dir",
                    bash_path(out_dir),
                    "--budget",
                    "low",
                    "--parallel",
                    "auto",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("- parallel-plan:", result.stdout)
            self.assertIn("- parallel-handoffs:", result.stdout)
            self.assertIn("- parallel-notes-dir:", result.stdout)
            self.assertTrue((out_dir / "04-parallel-plan.md").exists())
            self.assertTrue((out_dir / "04-parallel-handoffs.md").exists())
            self.assertTrue((out_dir / "04-parallel-notes").exists())
            self.assertIn("# Parallel Mode Plan", (out_dir / "04-parallel-plan.md").read_text(encoding=UTF8))
            self.assertIn("# Parallel Agent Handoffs", (out_dir / "04-parallel-handoffs.md").read_text(encoding=UTF8))
            self.assertIn(
                "spawn only the selected passes",
                (out_dir / "04-parallel-handoffs.md").read_text(encoding=UTF8),
            )

    def test_run_loop_structure_shape_stops_after_structure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Understand the problem before narrowing.

                ## Audience
                - Product leads
                - Operators
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Idea: Keep the quote visible.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Seeds

                - speed | trust | summaries hide the source quote | time to next action
                """,
            )
            out_dir = temp / "out-structure"

            result = run_command(
                [
                    *BASH,
                    bash_path(RUN_LOOP_SCRIPT),
                    "--brief",
                    bash_path(brief),
                    "--ideas",
                    bash_path(ideas),
                    "--tradeoff-seeds",
                    bash_path(tradeoffs),
                    "--out-dir",
                    bash_path(out_dir),
                    "--shape",
                    "structure",
                    "--parallel",
                    "auto",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("- shape: structure", result.stdout)
            self.assertIn("- summary:", result.stdout)
            self.assertIn("- packet: not generated", result.stdout)
            self.assertTrue((out_dir / "04-stage-summary.md").exists())
            self.assertTrue((out_dir / "05-axis-map.md").exists())
            self.assertFalse((out_dir / "06-assumption-inversions.md").exists())
            self.assertFalse((out_dir / "10-clusters.md").exists())
            self.assertFalse((out_dir / "20-tradeoffs.md").exists())
            self.assertFalse((out_dir / "30-compound-packet.md").exists())
            self.assertFalse((out_dir / "04-parallel-plan.md").exists())
            self.assertIn("shape: structure", (out_dir / "04-stage-summary.md").read_text(encoding=UTF8))

    def test_run_loop_explore_shape_stops_before_decide(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Understand the problem before narrowing.

                ## Audience
                - Product leads
                - Operators
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Idea: Keep the quote visible.
                - ID: I2
                  Idea: Compare actors and moments separately.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Seeds

                - speed | trust | summaries hide the source quote | time to next action
                """,
            )
            out_dir = temp / "out-explore"

            result = run_command(
                [
                    *BASH,
                    bash_path(RUN_LOOP_SCRIPT),
                    "--brief",
                    bash_path(brief),
                    "--ideas",
                    bash_path(ideas),
                    "--tradeoff-seeds",
                    bash_path(tradeoffs),
                    "--out-dir",
                    bash_path(out_dir),
                    "--shape",
                    "explore",
                    "--parallel",
                    "auto",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("- shape: explore", result.stdout)
            self.assertIn("- summary:", result.stdout)
            self.assertIn("- packet: not generated", result.stdout)
            self.assertTrue((out_dir / "04-stage-summary.md").exists())
            self.assertTrue((out_dir / "05-axis-map.md").exists())
            self.assertTrue((out_dir / "06-assumption-inversions.md").exists())
            self.assertTrue((out_dir / "07-anomaly-seeds.md").exists())
            self.assertTrue((out_dir / "10-clusters.md").exists())
            self.assertTrue((out_dir / "15-specificity.md").exists())
            self.assertFalse((out_dir / "20-tradeoffs.md").exists())
            self.assertFalse((out_dir / "30-compound-packet.md").exists())
            self.assertFalse((out_dir / "04-parallel-plan.md").exists())
            self.assertIn("shape: explore", (out_dir / "04-stage-summary.md").read_text(encoding=UTF8))

    def test_shape_rerun_clears_stale_downstream_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Understand the problem before narrowing.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Idea: Keep the quote visible.
                - ID: I2
                  Idea: Compare actors and moments separately.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Seeds

                - speed | trust | summaries hide the source quote | time to next action
                """,
            )
            out_dir = temp / "out"

            decide_result = run_command(
                [
                    *BASH,
                    bash_path(RUN_LOOP_SCRIPT),
                    "--brief",
                    bash_path(brief),
                    "--ideas",
                    bash_path(ideas),
                    "--tradeoff-seeds",
                    bash_path(tradeoffs),
                    "--out-dir",
                    bash_path(out_dir),
                    "--shape",
                    "decide",
                ]
            )
            self.assertEqual(decide_result.returncode, 0, decide_result.stdout + decide_result.stderr)
            self.assertTrue((out_dir / "20-tradeoffs.md").exists())
            self.assertTrue((out_dir / "30-compound-packet.md").exists())

            explore_result = run_command(
                [
                    *BASH,
                    bash_path(RUN_LOOP_SCRIPT),
                    "--brief",
                    bash_path(brief),
                    "--ideas",
                    bash_path(ideas),
                    "--tradeoff-seeds",
                    bash_path(tradeoffs),
                    "--out-dir",
                    bash_path(out_dir),
                    "--shape",
                    "explore",
                ]
            )
            self.assertEqual(explore_result.returncode, 0, explore_result.stdout + explore_result.stderr)
            self.assertFalse((out_dir / "20-tradeoffs.md").exists())
            self.assertFalse((out_dir / "30-compound-packet.md").exists())
            self.assertFalse((out_dir / "04-parallel-plan.md").exists())

    def test_merge_script_summarizes_parallel_note_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            notes_dir = temp / "04-parallel-notes"
            notes_dir.mkdir()
            write(
                notes_dir / "pressure-tradeoff-analyst.md",
                """
                # Parallel Pass Notes
                - agent: tradeoff-analyst
                - stage: pressure
                - merge-boundary: contradiction layer

                ## Findings
                - The strongest contradiction is speed versus quote trust.

                ## Keep
                - Preserve the quote-visible path in the shortlist.

                ## Risks
                - Do not merge this into clustering before tradeoff review.
                """,
            )

            result = run_command([PYTHON, str(MERGE_SCRIPT), "--notes-dir", str(notes_dir)])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("# Parallel Merge View", result.stdout)
            self.assertIn("## Pressure Merge", result.stdout)
            self.assertIn("tradeoff-analyst", result.stdout)
            self.assertIn("Preserve the quote-visible path in the shortlist.", result.stdout)


if __name__ == "__main__":
    unittest.main()
