from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
IN_MONOREPO_LAYOUT = PLUGIN_ROOT.parent.name == "plugins"
REDTEAM_SCRIPT = PLUGIN_ROOT / "scripts" / "redteam_skill_bundle.py"
HELP_SCRIPT = PLUGIN_ROOT / "scripts" / "skill-help.sh"
START_SESSION_SCRIPT = PLUGIN_ROOT / "scripts" / "start-session.sh"
EXPORT_SCRIPT = PLUGIN_ROOT / "scripts" / "export-public-repo.sh"
RUN_SESSION_SCRIPT = PLUGIN_ROOT / "scripts" / "run-session.sh"
INSTALL_SCRIPT = PLUGIN_ROOT / "scripts" / "install_to_codex.sh"
UNINSTALL_SCRIPT = PLUGIN_ROOT / "scripts" / "uninstall_from_codex.sh"
SURFACE_AUDIT_SCRIPT = PLUGIN_ROOT / "scripts" / "audit_surface.py"
PARALLEL_PLANNER_SCRIPT = PLUGIN_ROOT / "scripts" / "plan_parallel_mode.py"
PARALLEL_HANDOFF_SCRIPT = PLUGIN_ROOT / "scripts" / "build_parallel_handoffs.py"
PARALLEL_MERGE_SCRIPT = PLUGIN_ROOT / "scripts" / "merge_parallel_notes.py"
LICENSE_FILE = PLUGIN_ROOT / "LICENSE"
PLUGIN_GITIGNORE = PLUGIN_ROOT / ".gitignore"
PUBLIC_RELEASE_CHECKLIST = PLUGIN_ROOT / "PUBLIC_RELEASE_CHECKLIST.md"
ROOT_README = (PLUGIN_ROOT.parent.parent / "README.md") if IN_MONOREPO_LAYOUT else (PLUGIN_ROOT / "README.md")
PLUGIN_README = PLUGIN_ROOT / "README.md"
SHOWCASE_PACKET = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "30-compound-packet.md"
VISUAL_STRIP = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "run-loop-strip.svg"
TRANSCRIPT = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "terminal-transcript.md"
BEFORE_AFTER = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "before-after.md"
CAST_FILE = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "run-loop.cast"
PROMPT_RECIPES = PLUGIN_ROOT / "examples" / "prompt-recipes.md"


def run_command(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, check=False)


class ProductizationTests(unittest.TestCase):
    def test_help_script_lists_core_shortcuts(self) -> None:
        result = run_command(["bash", str(HELP_SCRIPT)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("compound-ideation: public front door", result.stdout)
        self.assertIn("ideate: short public front door", result.stdout)
        self.assertIn("ci-loop / loop", result.stdout)
        self.assertIn("scripts/run-session.sh", result.stdout)
        self.assertIn("scripts/run-loop.sh", result.stdout)
        self.assertIn("plan_parallel_mode.py", result.stdout)
        self.assertIn("build_parallel_handoffs.py", result.stdout)
        self.assertIn("merge_parallel_notes.py", result.stdout)
        self.assertIn("agents/*.md = optional role prompts", result.stdout)
        self.assertIn("synth deep", result.stdout)
        self.assertIn("Auto route:", result.stdout)
        self.assertIn("09-idea-bank.md", result.stdout)
        self.assertIn("18-tradeoff-seeds.md", result.stdout)

    def test_front_door_help_script_exists(self) -> None:
        result = run_command(["bash", str(HELP_SCRIPT), "compound-ideation"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Compound Ideation Quick Start", result.stdout)
        self.assertIn("ideate로 이 문제를 먼저 구조화해줘", result.stdout)
        self.assertIn("compound-ideation로 이 메모 뭉치를 명확한 bullet ideas로 발산해줘", result.stdout)
        self.assertIn("what phenomenon/problem are we working on?", result.stdout)
        self.assertIn("2 hypotheses is a good decision default", result.stdout)
        self.assertIn('pure "해줘" is too ambiguous', result.stdout)
        self.assertIn('parallel하게 봐줘', result.stdout)
        self.assertIn("If context is too thin", result.stdout)
        self.assertIn("before choosing a stage", result.stdout)
        self.assertIn("keep them bounded", result.stdout)
        self.assertNotIn("tradeoff-analyst", result.stdout)
        self.assertNotIn("synthesis-editor", result.stdout)

    def test_start_session_scaffolds_current_loop_inputs(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            result = run_command(
                [
                    "bash",
                    str(START_SESSION_SCRIPT),
                    "demo-session",
                    temp_dir_name,
                ]
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            session_dir = Path(temp_dir_name) / "demo-session"
            self.assertTrue((session_dir / "00-brief.md").exists())
            self.assertTrue((session_dir / "09-idea-bank.md").exists())
            self.assertTrue((session_dir / "18-tradeoff-seeds.md").exists())
            self.assertFalse((session_dir / "11-assumption-log.md").exists())
            self.assertFalse((session_dir / "20-tradeoff-canvas.md").exists())
            self.assertIn("Generated outputs will appear as:", result.stdout)
            self.assertIn("scripts/run-session.sh . --budget low --synth-mode deep --parallel auto", result.stdout)

    def test_run_session_wrapper_executes_current_contract(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            session_dir = Path(temp_dir_name) / "demo-session"
            session_dir.mkdir()
            (session_dir / "00-brief.md").write_text(
                "# Ideation Brief\n\n## Goal\n- Turn messy notes into a shortlist.\n"
            )
            (session_dir / "09-idea-bank.md").write_text(
                "# Idea Bank\n\n## Raw Ideas\n- ID: I1\n  Idea: Keep the original quote visible.\n"
            )
            (session_dir / "18-tradeoff-seeds.md").write_text(
                "# Tradeoff Seeds\n\n- speed of synthesis | trust in interpretation | summaries hide the source quote | time to next action\n"
            )
            result = run_command(["bash", str(RUN_SESSION_SCRIPT), str(session_dir), "--budget", "low"])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((session_dir / "30-compound-packet.md").exists())
            self.assertIn("# Loop Run Complete", result.stdout)

    def test_export_script_creates_public_safe_tree(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            export_dir = Path(temp_dir_name) / "compound-ideation"
            result = run_command(["bash", str(EXPORT_SCRIPT), str(export_dir)])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((export_dir / "README.md").exists())
            self.assertTrue((export_dir / "scripts" / "run-loop.sh").exists())
            self.assertFalse((export_dir / "examples" / "sessions").exists())
            self.assertFalse(any(export_dir.glob("**/__pycache__")))
            self.assertIn("# Public Export Complete", result.stdout)
            standalone_redteam = run_command(["python3", str(export_dir / "scripts" / "redteam_skill_bundle.py")])
            self.assertEqual(standalone_redteam.returncode, 0, standalone_redteam.stdout + standalone_redteam.stderr)
            self.assertIn("[PASS] skill bundle redteam checks passed", standalone_redteam.stdout)

    def test_readme_surfaces_exist(self) -> None:
        self.assertTrue(LICENSE_FILE.exists())
        self.assertTrue(EXPORT_SCRIPT.exists())
        self.assertTrue(RUN_SESSION_SCRIPT.exists())
        self.assertTrue(INSTALL_SCRIPT.exists())
        self.assertTrue(UNINSTALL_SCRIPT.exists())
        self.assertTrue(SURFACE_AUDIT_SCRIPT.exists())
        self.assertTrue(PARALLEL_PLANNER_SCRIPT.exists())
        self.assertTrue(PARALLEL_HANDOFF_SCRIPT.exists())
        self.assertTrue(PARALLEL_MERGE_SCRIPT.exists())
        self.assertTrue(PLUGIN_GITIGNORE.exists())
        self.assertTrue(PUBLIC_RELEASE_CHECKLIST.exists())
        if IN_MONOREPO_LAYOUT:
            self.assertTrue(ROOT_README.exists())
        self.assertTrue(PLUGIN_README.exists())
        self.assertTrue(SHOWCASE_PACKET.exists())
        self.assertTrue(VISUAL_STRIP.exists())
        self.assertTrue(TRANSCRIPT.exists())
        self.assertTrue(BEFORE_AFTER.exists())
        self.assertTrue(CAST_FILE.exists())
        self.assertTrue(PROMPT_RECIPES.exists())
        if IN_MONOREPO_LAYOUT:
            self.assertIn("compound-ideation", ROOT_README.read_text())
            self.assertIn("say `ideate로 이 문제를 먼저 구조화해줘`", ROOT_README.read_text())
            self.assertNotIn("classick-compound-ideation", ROOT_README.read_text())
            self.assertNotIn("/Users/jhyuck/Classick/", ROOT_README.read_text())
            self.assertIn("say `compound-ideation로 이 메모를 bullet ideas로 발산해줘`", ROOT_README.read_text())
            self.assertIn("prompt-recipes.md", ROOT_README.read_text())
            self.assertIn("terminal-transcript.md", ROOT_README.read_text())
        self.assertIn("MIT License", LICENSE_FILE.read_text())
        self.assertIn("Permission is hereby granted", LICENSE_FILE.read_text())
        self.assertIn("ci-loop", PLUGIN_README.read_text())
        self.assertIn("ideate", PLUGIN_README.read_text())
        self.assertIn("compound-ideation", PLUGIN_README.read_text())
        self.assertNotIn("classick-compound-ideation", PLUGIN_README.read_text())
        self.assertNotIn("/Users/jhyuck/Classick/", PLUGIN_README.read_text())
        self.assertIn("If you only want one public trigger", PLUGIN_README.read_text())
        self.assertIn("You do not need to know `axis`, `tradeoff`, or `synth`", PLUGIN_README.read_text())
        self.assertIn("what phenomenon or problem", PLUGIN_README.read_text())
        self.assertIn("real deterministic execution path today", PLUGIN_README.read_text())
        self.assertIn("## What Files Actually Matter", PLUGIN_README.read_text())
        self.assertIn("examples/sessions/` = legacy or private-style examples", PLUGIN_README.read_text())
        self.assertIn("agents/*.md` = optional second-pass prompts", PLUGIN_README.read_text())
        self.assertIn("plan_parallel_mode.py", PLUGIN_README.read_text())
        self.assertIn("build_parallel_handoffs.py", PLUGIN_README.read_text())
        self.assertIn("merge_parallel_notes.py", PLUGIN_README.read_text())
        self.assertIn("--parallel auto", PLUGIN_README.read_text())
        self.assertIn("follow the loop docs", PLUGIN_README.read_text())
        self.assertNotIn("tradeoff-analyst", PLUGIN_README.read_text())
        self.assertNotIn("synthesis-editor", PLUGIN_README.read_text())
        self.assertIn("License: [MIT](LICENSE)", PLUGIN_README.read_text())
        self.assertIn("## Install In Codex", PLUGIN_README.read_text())
        self.assertIn("install_to_codex.sh", PLUGIN_README.read_text())
        self.assertIn("uninstall_from_codex.sh", PLUGIN_README.read_text())
        self.assertIn("$compound-ideation", PLUGIN_README.read_text())
        self.assertIn("run-loop-strip.svg", PLUGIN_README.read_text())
        self.assertIn("prompt-recipes.md", PLUGIN_README.read_text())
        self.assertIn("terminal-transcript.md", PLUGIN_README.read_text())
        self.assertIn("PUBLIC_RELEASE_CHECKLIST.md", PLUGIN_README.read_text())
        self.assertIn("export-public-repo.sh", PLUGIN_README.read_text())
        self.assertIn("run-session.sh", PLUGIN_README.read_text())
        self.assertIn("audit_surface.py", PLUGIN_README.read_text())
        self.assertIn("__pycache__/", PLUGIN_GITIGNORE.read_text())
        self.assertIn("examples/sessions/", PUBLIC_RELEASE_CHECKLIST.read_text())
        self.assertIn("Do Not Copy", PUBLIC_RELEASE_CHECKLIST.read_text())
        self.assertIn("export-public-repo.sh", PUBLIC_RELEASE_CHECKLIST.read_text())
        self.assertIn("run-session.sh", PUBLIC_RELEASE_CHECKLIST.read_text())
        self.assertIn("## Applied Techniques", SHOWCASE_PACKET.read_text())
        self.assertIn("## Hypotheses To Test", SHOWCASE_PACKET.read_text())
        self.assertLess(
            SHOWCASE_PACKET.read_text().index("## Hypotheses To Test"),
            SHOWCASE_PACKET.read_text().index("## Strong Clusters"),
        )
        self.assertIn("Run the smallest useful version", SHOWCASE_PACKET.read_text())
        self.assertNotIn("Prototype the thinnest version", SHOWCASE_PACKET.read_text())
        self.assertIn("<svg", VISUAL_STRIP.read_text())
        self.assertIn("compound-ideation", VISUAL_STRIP.read_text())
        self.assertIn("Open the packet and start with H1", VISUAL_STRIP.read_text())
        self.assertIn("## 2. Run The Deterministic Loop", TRANSCRIPT.read_text())
        self.assertIn("## The Useful Compression", BEFORE_AFTER.read_text())
        self.assertIn('"version": 2', CAST_FILE.read_text())
        self.assertIn("## Recipe 0: One Name Only", PROMPT_RECIPES.read_text())
        self.assertIn("ideate로 이 문제를 먼저 구조화해줘", PROMPT_RECIPES.read_text())
        self.assertIn("## Recipe 1: Low-Context Intake", PROMPT_RECIPES.read_text())
        self.assertIn("## Recipe 2: General Phenomenon To Hypotheses", PROMPT_RECIPES.read_text())
        self.assertIn("## Recipe 7: Real Parallel Second Opinions", PROMPT_RECIPES.read_text())

    def test_redteam_bundle_audit_passes(self) -> None:
        result = run_command(["python3", str(REDTEAM_SCRIPT)])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[PASS] skill bundle redteam checks passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
