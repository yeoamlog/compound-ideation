from __future__ import annotations

import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

from path_helpers import PYTHON, UTF8


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SYNTHESIS_SCRIPT = PLUGIN_ROOT / "skills/compound-synthesis/scripts/render_compound_packet.py"
CLUSTER_SCRIPT = PLUGIN_ROOT / "skills/idea-clusterer/scripts/cluster_markdown_ideas.py"
SPECIFICITY_SCRIPT = PLUGIN_ROOT / "skills/specificity-distiller/scripts/extract_specificity.py"
TRADEOFF_SCRIPT = PLUGIN_ROOT / "skills/triz-tradeoff-finder/scripts/build_tradeoff_canvas.py"


def write(path: Path, content: str) -> Path:
    path.write_text(textwrap.dedent(content).strip() + "\n", encoding=UTF8)
    return path


def run_command(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, encoding=UTF8, check=False)


class CompoundSynthesisTests(unittest.TestCase):
    def run_synthesis(
        self,
        brief: Path,
        clusters: Path,
        tradeoffs: Path,
        specificity: Path | None = None,
        axes: Path | None = None,
        *,
        budget: str | None = None,
        mode: str | None = None,
        top_k: int | None = None,
        applied_techniques: list[str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        command = [
            PYTHON,
            str(SYNTHESIS_SCRIPT),
            "--brief",
            str(brief),
            "--clusters",
            str(clusters),
            "--tradeoffs",
            str(tradeoffs),
        ]
        if specificity is not None:
            command.extend(["--specificity", str(specificity)])
        if axes is not None:
            command.extend(["--axes", str(axes)])
        if budget is not None:
            command.extend(["--budget", budget])
        if mode is not None:
            command.extend(["--mode", mode])
        if top_k is not None:
            command.extend(["--top-k", str(top_k)])
        if applied_techniques is not None:
            for technique in applied_techniques:
                command.extend(["--applied-technique", technique])
        return run_command(command)

    def test_generates_ranked_bets_and_budget_packet_from_idea_bank(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Help solo operators turn interview notes into sharper experiments.

                ## Audience
                - Independent founders running weekly customer calls.

                ## Constraints
                - Must fit inside a 30 minute weekly ritual.

                ## Anti-Goals
                - Do not generate generic brainstorm lists.

                ## Tradeoffs To Watch
                - More structure can slow capture.

                ## Evaluation Axes
                - Speed to insight.
                - Novelty of experiment ideas.

                ## Evidence
                - Founders already keep messy notes in markdown and chat.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Lens: operator-reality
                  Idea: Turn every interview transcript into a three-bet experiment slate.
                  Why now: Solo founders already paste notes into LLM chats after each call.

                - ID: I2
                  Lens: failure-first
                  Idea: Flag the one sentence that would make a user refuse the product.
                  Why now: Teams ship too fast and only notice trust breaks during launch week.

                ## Outliers Worth Saving
                - ID: I3
                  Idea: A founder only trusts the system when the original quote stays visible beside the summary.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                - T1 | speed of synthesis | trust in interpretation | faster summaries hide the source quote | minutes from call to experiment slate
                - T2 | idea novelty | operator confidence | stranger bets feel less defensible in team reviews | experiment adoption rate
                """,
            )
            specificity = write(
                temp / "specificity.md",
                """
                # Specificity Report

                - S1 | idea=I1 | score=6 | signals=actor,timing,rare-terms | text=Turn every Friday interview transcript into a three-bet experiment slate for solo SaaS founders. | support=Solo founders already paste notes into LLM chats after each call.
                - S2 | idea=I3 | score=5 | signals=timing,rare-terms | text=Keep the exact refusal quote visible during launch-week planning.
                """,
            )

            result = self.run_synthesis(brief, ideas, tradeoffs, specificity, budget="low")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("## Applied Techniques", result.stdout)
            self.assertIn("- structure: brief framing", result.stdout)
            self.assertIn("- pressure: TRIZ contradiction scan", result.stdout)
            self.assertIn("## Decision Summary", result.stdout)
            self.assertLess(result.stdout.index("## Hypotheses To Test"), result.stdout.index("## Strong Clusters"))
            self.assertIn("### Hypothesis H1", result.stdout)
            self.assertIn("- idea-ref: I1", result.stdout)
            self.assertIn("- tradeoff-ref: T1", result.stdout)
            self.assertIn("- specificity-ref: S1", result.stdout)
            self.assertIn("- hypothesis:", result.stdout)
            self.assertIn("- cheap-test:", result.stdout)
            self.assertIn("Run the smallest useful version", result.stdout)
            self.assertNotIn("Prototype the thinnest version", result.stdout)
            self.assertIn("- failure-signal:", result.stdout)
            self.assertIn("- failure-signal-1:", result.stdout)
            self.assertIn("- failure-signal-2:", result.stdout)
            self.assertIn("## Budget Packet", result.stdout)
            self.assertIn("H1 | idea=I1", result.stdout)
            self.assertIn("tradeoff=T1", result.stdout)
            self.assertIn("failure=", result.stdout)

    def test_deep_mode_adds_reasoning_and_critique_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn research notes into weekly decisions that teams actually trust.

                ## Audience
                - Product teams reviewing notes together.

                ## Constraints
                - Must fit into one weekly review cycle.

                ## Evaluation Axes
                - Time to next action.
                - Confidence in the recommendation.

                ## Evidence
                - Teams already keep notes, quotes, and transcripts in markdown.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Lens: operator-reality
                  Idea: Keep the original quote visible beside every generated recommendation.
                  Why now: Review meetings stall when nobody trusts a summary without the source quote.

                - ID: I2
                  Lens: failure-first
                  Idea: Flag the sentence most likely to trigger refusal before the team picks a next experiment.
                  Why now: Teams only notice trust breaks during launch week.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                - T1 | speed of synthesis | trust in interpretation | faster summaries hide the source quote | time to next action
                - T2 | earlier refusal detection | false alarms | dramatic warnings can distract the team | share of correct refusal flags
                """,
            )
            specificity = write(
                temp / "specificity.md",
                """
                # Specificity Report

                - S1 | idea=I1 | score=6 | signals=actor,rare-terms | text=Keep the original interview quote visible beside each recommendation. | support=Teams already keep notes, quotes, and transcripts in markdown.
                - S2 | idea=I2 | score=5 | signals=timing,rare-terms | text=Flag the refusal sentence before the weekly review. | support=Teams only notice trust breaks during launch week.
                """,
            )

            result = self.run_synthesis(brief, ideas, tradeoffs, specificity, budget="low", mode="deep")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("- reasoning-mode: deep", result.stdout)
            self.assertIn("- deep-scorecard:", result.stdout)
            self.assertIn("- mechanism:", result.stdout)
            self.assertIn("- why-this-could-work:", result.stdout)
            self.assertIn("- strongest-objection:", result.stdout)
            self.assertIn("- what-would-change-my-mind:", result.stdout)
            self.assertIn("- decision-trigger:", result.stdout)
            self.assertNotIn("If we apply '", result.stdout)
            self.assertIn("## Deep Critique Summary", result.stdout)

    def test_deep_mode_keeps_timing_phrasing_natural(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn each customer call into a sharper follow-up step.

                ## Audience
                - Solo founders working through notes after each call.

                ## Constraints
                - Must fit after each call.

                ## Evaluation Axes
                - Minutes from call to experiment slate.

                ## Evidence
                - Founders already paste notes into chat after each call.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Lens: operator-reality
                  Idea: Turn every customer call into a follow-up slate immediately after the call.
                  Why now: This only works after each call.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                - T1 | speed of drafting | stale context | waiting makes the note less useful | minutes from call to experiment slate
                """,
            )
            specificity = write(
                temp / "specificity.md",
                """
                # Specificity Report

                - S1 | idea=I1 | score=6 | signals=timing,rare-terms | text=Turn every customer call into a follow-up slate immediately after the call. | support=This only works after each call.
                """,
            )

            result = self.run_synthesis(brief, ideas, tradeoffs, specificity, budget="low", mode="deep")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("- reasoning-mode: deep", result.stdout)
            self.assertNotIn("during after each call", result.stdout)
            self.assertNotIn("before after each call", result.stdout)
            self.assertIn("timing-fragility: if the effect only appears after each call and disappears outside that window, the mechanism is too timing-dependent.", result.stdout)

    def test_decision_summary_mentions_parallel_reflection_when_planning_was_applied(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn dense notes into a tighter shortlist.

                ## Audience
                - Product leads.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Idea: Keep the quote visible beside each recommendation.
                  Why now: Notes pile up after each call.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Seeds

                - speed of synthesis | trust in interpretation | summaries hide the source quote | time to next action
                """,
            )
            specificity = write(
                temp / "specificity.md",
                """
                # Specificity Hooks
                - S1 | idea=I1 | score=4 | signals=timing,rare-terms | text=Keep the quote visible beside each recommendation. | support=Notes pile up after each call.
                """,
            )

            result = self.run_synthesis(
                brief,
                ideas,
                tradeoffs,
                specificity,
                budget="low",
                mode="deep",
                applied_techniques=["meta::contextual parallel planning"],
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("- parallel-reflection: A bounded second-opinion plan was prepared because the brief looked dense enough to benefit from multiple passes.", result.stdout)

    def test_accepts_cluster_report_with_member_refs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Make research notes produce weekly product decisions.

                ## Audience
                - Product teams reviewing notes together.

                ## Constraints
                - Cannot require a brand new repository.
                """,
            )
            clusters = write(
                temp / "clusters.md",
                """
                # Idea Clusters

                ## Cluster 1: trust / quote / workflow
                - cluster-id: C1
                - size: 2
                - member: I1 :: Keep the original quote beside every generated recommendation.
                - member: I2 :: Build a weekly ritual that turns user interviews into three experiments.

                ## Cluster 2: risk / refusal
                - cluster-id: C2
                - size: 1
                - member: I3 :: Flag the sentence most likely to trigger refusal.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                | ID | Improve | Worsens | Why It Matters | Metric | TRIZ Direction |
                |---|---|---|---|---|---|
                | T1 | speed of synthesis | trust in interpretation | faster summaries hide the source quote | time to decision | prior action, segmentation |
                """,
            )

            result = self.run_synthesis(brief, clusters, tradeoffs)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("- C1 [trust / quote / workflow]:", result.stdout)
            self.assertIn("- idea-ref: I1", result.stdout)
            self.assertIn("- tradeoff-ref: T1", result.stdout)
            self.assertIn("## Hypotheses To Test", result.stdout)

    def test_ignores_singleton_echoes_when_cluster_members_already_exist(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn user research into weekly action items.

                ## Audience
                - Product leads running synthesis reviews.

                ## Constraints
                - Must stay lightweight for a weekly meeting.
                """,
            )
            clusters = write(
                temp / "clusters.md",
                """
                # Idea Clusters

                ## Cluster 1: trust / quote / workflow
                - cluster-id: C1
                - size: 2
                - member: I1 :: Keep the original quote beside every generated recommendation.
                - member: I2 :: Build a weekly ritual that turns user interviews into three experiments.

                ## Singletons Worth Reviewing
                - member: I1 :: Keep the original quote beside every generated recommendation.
                - member: I2 :: Build a weekly ritual that turns user interviews into three experiments.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                | ID | Improve | Worsens | Why It Matters | Metric | TRIZ Direction |
                |---|---|---|---|---|---|
                | T1 | speed of synthesis | trust in interpretation | faster summaries hide the source quote | time to decision | prior action, segmentation |
                """,
            )

            result = self.run_synthesis(brief, clusters, tradeoffs, budget="low")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.count("- idea-ref: I1"), 1)
            self.assertEqual(result.stdout.count("- idea-ref: I2"), 1)
            self.assertIn("| idea=I1 |", result.stdout)
            self.assertIn("| idea=I2 |", result.stdout)

    def test_selects_different_primary_failure_dimensions_when_risks_diverge(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn research notes into testable weekly decisions.

                ## Audience
                - Product leads running weekly synthesis meetings.

                ## Constraints
                - Must fit inside a 20 minute weekly review.

                ## Evaluation Axes
                - Time to next experiment.
                - Confidence in the recommendation.

                ## Evidence
                - Teams already keep messy interview notes and quotes in markdown.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Lens: operator-reality
                  Idea: Keep the original quote visible beside every generated recommendation.
                  Why now: Review meetings stall when nobody trusts a summary without the source quote.

                - ID: I2
                  Lens: operator-reality
                  Idea: Build a weekly ritual that turns interview notes into three experiments before the meeting starts.
                  Why now: Product leads need the ritual to fit inside one weekly review.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                - T1 | speed of synthesis | trust in interpretation | hiding the quote makes teams doubt the recommendation | time to next experiment
                - T2 | structure of the weekly review | operator load | extra prep steps make the ritual feel heavy | minutes spent preparing the meeting
                """,
            )
            specificity = write(
                temp / "specificity.md",
                """
                # Specificity Report

                - S1 | idea=I1 | score=6 | signals=actor,rare-terms | text=Keep the original interview quote visible beside each recommendation. | support=Teams already keep messy interview notes and quotes in markdown.
                - S2 | idea=I2 | score=6 | signals=timing,actor | text=Turn every Thursday note review into a three-experiment ritual before the meeting. | support=Product leads need the ritual to fit inside one weekly review.
                """,
            )

            result = self.run_synthesis(brief, ideas, tradeoffs, specificity, budget="low")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("- failure-signal-1: trust-loss:", result.stdout)
            self.assertIn("- failure-signal-1: operator-load:", result.stdout)
            self.assertIn("failure=trust-loss/", result.stdout)
            self.assertIn("failure=operator-load/", result.stdout)

    def test_axis_map_applies_failure_pressure_to_synthesis(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn note reviews into reliable next actions.

                ## Audience
                - Research operators preparing weekly recommendation reviews.

                ## Constraints
                - Must stay easy to audit during the meeting.

                ## Evaluation Axes
                - Time to next action.
                - Confidence in the recommendation.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Lens: operator-reality
                  Idea: Keep mixed-signal note reviews in an assisted recommendation dashboard.
                  Why now: Teams need a calmer review flow before the weekly meeting.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                - T1 | time to next action | operator confidence | mixed-signal recommendations are hard to audit | time to next action
                """,
            )
            axes = write(
                temp / "axes.md",
                """
                # Problem Axis Map

                ## confidence
                - why: explore how the problem changes across confidence states
                - values: low-signal, mixed-signal, high-signal

                ## control
                - why: explore how much the workflow is delegated
                - values: manual, assisted, automated

                ## surface
                - why: explore where the work shows up
                - values: note, dashboard, report
                """,
            )

            result = self.run_synthesis(brief, ideas, tradeoffs, axes=axes, budget="medium")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("- axis-pressure: confidence, control, surface", result.stdout)
            self.assertIn("- failure-signal-1: observability-gap:", result.stdout)

    def test_top_k_can_expand_shortlist_beyond_two(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - Turn a messy problem into a ranked shortlist.

                ## Audience
                - Small product team.
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Lens: operator-reality
                  Idea: Keep the source quote visible beside each recommendation.

                - ID: I2
                  Lens: failure-first
                  Idea: Flag the sentence most likely to trigger refusal.

                - ID: I3
                  Lens: operator-reality
                  Idea: Turn the weekly review into a three-experiment ritual.
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                - T1 | speed of synthesis | trust in interpretation | faster summaries hide the source quote | time to next action
                - T2 | structure of the weekly review | operator load | extra prep steps make the ritual feel heavy | prep minutes
                """,
            )

            result = self.run_synthesis(brief, ideas, tradeoffs, budget="medium", top_k=3)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("## Hypotheses To Test", result.stdout)
            self.assertIn("### Hypothesis H3", result.stdout)

    def test_upstream_scripts_emit_schema_refs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID: I1
                  Lens: operator-reality
                  Idea: Turn every interview transcript into a three-bet experiment slate.
                  Why now: Solo founders already paste notes into LLM chats after each call.

                - ID: I2
                  Lens: failure-first
                  Idea: Flag the one sentence that would make a user refuse the product.
                  Why now: Teams ship too fast and only notice trust breaks during launch week.
                """,
            )
            raw_tradeoffs = write(
                temp / "raw-tradeoffs.md",
                """
                # Tradeoff Canvas

                - speed of synthesis | trust in interpretation | faster summaries hide the source quote | minutes from call to experiment slate
                """,
            )

            cluster_result = run_command([PYTHON, str(CLUSTER_SCRIPT), str(ideas)])
            specificity_result = run_command([PYTHON, str(SPECIFICITY_SCRIPT), str(ideas)])
            tradeoff_result = run_command([PYTHON, str(TRADEOFF_SCRIPT), str(raw_tradeoffs)])

            self.assertEqual(cluster_result.returncode, 0, cluster_result.stderr)
            self.assertIn("- member: I1 ::", cluster_result.stdout)
            self.assertIn("- cluster-id: C1", cluster_result.stdout)

            self.assertEqual(specificity_result.returncode, 0, specificity_result.stderr)
            self.assertIn("- S1 | idea=I1", specificity_result.stdout)

            self.assertEqual(tradeoff_result.returncode, 0, tradeoff_result.stderr)
            self.assertIn("| ID | Improve | Worsens | Why It Matters | Metric | TRIZ Direction |", tradeoff_result.stdout)
            self.assertIn("| T1 | speed of synthesis | trust in interpretation |", tradeoff_result.stdout)

    def test_rejects_template_only_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            brief = write(
                temp / "brief.md",
                """
                # Ideation Brief

                ## Goal
                - What outcome should exist if this session works?
                """,
            )
            ideas = write(
                temp / "ideas.md",
                """
                # Idea Bank

                ## Raw Ideas
                - ID:
                  Lens:
                  Idea:
                  Why now:
                """,
            )
            tradeoffs = write(
                temp / "tradeoffs.md",
                """
                # Tradeoff Canvas

                - improve | worsens | why this matters | metric
                """,
            )

            result = self.run_synthesis(brief, ideas, tradeoffs)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("No substantive", result.stderr)


if __name__ == "__main__":
    unittest.main()
