from __future__ import annotations

import os
import subprocess
import unittest
from pathlib import Path

from path_helpers import BASH, PYTHON, UTF8, bash_path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
IN_MONOREPO_LAYOUT = PLUGIN_ROOT.parent.name == "plugins"
PLUGIN_JSON = PLUGIN_ROOT / ".codex-plugin" / "plugin.json"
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
PROJECT_MEMORY_SCRIPT = PLUGIN_ROOT / "scripts" / "update_project_memory.py"
USER_PROFILE_SCRIPT = PLUGIN_ROOT / "scripts" / "update_user_profile.py"
INFER_SHAPE_SCRIPT = PLUGIN_ROOT / "scripts" / "infer_session_shape.py"
RESOLVE_DEFAULTS_SCRIPT = PLUGIN_ROOT / "scripts" / "resolve_user_defaults.py"
LICENSE_FILE = PLUGIN_ROOT / "LICENSE"
PLUGIN_GITIGNORE = PLUGIN_ROOT / ".gitignore"
GITATTRIBUTES = PLUGIN_ROOT / ".gitattributes"
PUBLIC_RELEASE_CHECKLIST = PLUGIN_ROOT / "PUBLIC_RELEASE_CHECKLIST.md"
ROOT_README = (PLUGIN_ROOT.parent.parent / "README.md") if IN_MONOREPO_LAYOUT else (PLUGIN_ROOT / "README.md")
PLUGIN_README = PLUGIN_ROOT / "README.md"
SHOWCASE_PACKET = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "30-compound-packet.md"
VISUAL_STRIP = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "run-loop-strip.svg"
TRANSCRIPT = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "terminal-transcript.md"
BEFORE_AFTER = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "before-after.md"
CAST_FILE = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "run-loop.cast"
PROMPT_RECIPES = PLUGIN_ROOT / "examples" / "prompt-recipes.md"


def run_command(command: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged_env = dict(os.environ)
    merged_env.setdefault("PYTHONUTF8", "1")
    if env:
        merged_env.update(env)
    normalized = list(command)
    if normalized and normalized[0] == "python3":
        normalized[0] = PYTHON
    elif normalized and normalized[0] == "bash":
        wsl_env_entries = [entry for entry in merged_env.get("WSLENV", "").split(":") if entry]
        for key in ("COMPOUND_IDEATION_PROFILE_HOME", "COMPOUND_IDEATION_HOME", "CLASSICK_COMPOUND_IDEATION_HOME"):
            if key in merged_env:
                entry = f"{key}/p"
                if entry not in wsl_env_entries:
                    wsl_env_entries.append(entry)
        if wsl_env_entries:
            merged_env["WSLENV"] = ":".join(wsl_env_entries)
        normalized = [*BASH] + [
            bash_path(value) if isinstance(value, str) and len(value) >= 3 and value[1:3] in (":\\", ":/") else value
            for value in normalized[1:]
        ]
    return subprocess.run(normalized, capture_output=True, encoding=UTF8, check=False, env=merged_env)


def default_project_slug() -> str:
    workspace_root = PLUGIN_ROOT.parent.parent if IN_MONOREPO_LAYOUT else PLUGIN_ROOT
    return workspace_root.name.lower().replace(" ", "-")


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
        self.assertIn("update_project_memory.py", result.stdout)
        self.assertIn("update_user_profile.py", result.stdout)
        self.assertIn("infer_session_shape.py", result.stdout)
        self.assertIn("resolve_user_defaults.py", result.stdout)
        self.assertIn("agents/*.md = optional role prompts", result.stdout)
        self.assertIn("synth deep", result.stdout)
        self.assertIn("Auto route:", result.stdout)
        self.assertIn("09-idea-bank.md", result.stdout)
        self.assertIn("18-tradeoff-seeds.md", result.stdout)
        self.assertIn(".compound-ideation/projects/<project>/memory.md", result.stdout)

    def test_shell_scripts_are_declared_lf_for_windows_clones(self) -> None:
        self.assertTrue(GITATTRIBUTES.exists())
        self.assertIn("*.sh text eol=lf", GITATTRIBUTES.read_text(encoding=UTF8))

    def test_plugin_manifest_points_to_public_repo(self) -> None:
        manifest_text = PLUGIN_JSON.read_text(encoding=UTF8)
        self.assertIn("https://github.com/yeoamlog/compound-ideation", manifest_text)
        self.assertNotIn("https://github.com/yeoamlog/Classick", manifest_text)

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
        self.assertIn("promote only survivors", result.stdout)
        self.assertIn("$CODEX_HOME/compound-ideation/profile.md", result.stdout)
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
            self.assertTrue((session_dir / ".compound-session.json").exists())
            self.assertIn("Project memory will live under:", result.stdout)
            self.assertFalse((session_dir / "11-assumption-log.md").exists())
            self.assertFalse((session_dir / "20-tradeoff-canvas.md").exists())
            self.assertIn("Generated outputs will appear as:", result.stdout)
            self.assertIn("Run scripts/run-session.sh .", result.stdout)
            self.assertIn("auto-routes to structure/explore/decide", result.stdout)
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
            memory_root = session_dir.parent / ".compound-ideation" / "projects" / default_project_slug()
            self.assertTrue((memory_root / "memory.md").exists())
            self.assertTrue((memory_root / "state.json").exists())
            self.assertIn("- project-memory:", result.stdout)
            memory_text = (memory_root / "memory.md").read_text(encoding=UTF8)
            self.assertIn("## Distilled Summary", memory_text)
            self.assertIn("## Survivors", memory_text)
            self.assertIn("# Loop Run Complete", result.stdout)
            self.assertIn("- budget: low", result.stdout)

    def test_run_session_structure_does_not_update_project_memory(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            session_dir = Path(temp_dir_name) / "demo-session"
            session_dir.mkdir()
            (session_dir / "00-brief.md").write_text(
                "# Ideation Brief\n\n## Goal\n- Clarify the problem before narrowing.\n"
            )
            result = run_command(["bash", str(RUN_SESSION_SCRIPT), str(session_dir), "--shape", "structure"])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            memory_root = session_dir.parent / ".compound-ideation" / "projects" / default_project_slug()
            self.assertFalse(memory_root.exists())
            self.assertIn("- project-memory: not updated", result.stdout)

    def test_run_session_auto_routes_structure_from_brief_only(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            session_dir = Path(temp_dir_name) / "demo-session"
            session_dir.mkdir()
            (session_dir / "00-brief.md").write_text(
                "# Ideation Brief\n\n## Goal\n- Clarify the problem before narrowing.\n"
            )
            (session_dir / "09-idea-bank.md").write_text(
                (PLUGIN_ROOT / "assets" / "idea-bank-template.md").read_text(encoding=UTF8)
            )
            (session_dir / "18-tradeoff-seeds.md").write_text(
                (PLUGIN_ROOT / "assets" / "tradeoff-seeds-template.md").read_text(encoding=UTF8)
            )
            result = run_command(["bash", str(RUN_SESSION_SCRIPT), str(session_dir)])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("- shape: structure", result.stdout)
            self.assertFalse((session_dir / "30-compound-packet.md").exists())

    def test_run_session_auto_routes_explore_when_ideas_exist(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            session_dir = Path(temp_dir_name) / "demo-session"
            session_dir.mkdir()
            (session_dir / "00-brief.md").write_text(
                "# Ideation Brief\n\n## Goal\n- Generate idea candidates before narrowing.\n"
            )
            (session_dir / "09-idea-bank.md").write_text(
                "# Idea Bank\n\n## Raw Ideas\n- ID: I1\n  Lens: friction\n  Idea: Show the original quote beside every recommendation.\n"
            )
            (session_dir / "18-tradeoff-seeds.md").write_text(
                (PLUGIN_ROOT / "assets" / "tradeoff-seeds-template.md").read_text(encoding=UTF8)
            )
            result = run_command(["bash", str(RUN_SESSION_SCRIPT), str(session_dir)])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("- shape: explore", result.stdout)
            self.assertTrue((session_dir / "10-clusters.md").exists())
            self.assertFalse((session_dir / "30-compound-packet.md").exists())

    def test_run_session_project_override_separates_memory(self) -> None:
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
            result = run_command(
                ["bash", str(RUN_SESSION_SCRIPT), str(session_dir), "--budget", "low", "--project", "demo-memory"]
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            override_memory = session_dir.parent / ".compound-ideation" / "projects" / "demo-memory"
            default_memory = session_dir.parent / ".compound-ideation" / "projects" / default_project_slug()
            self.assertTrue((override_memory / "memory.md").exists())
            self.assertFalse(default_memory.exists())
            self.assertIn("- project: demo-memory", result.stdout)

    def test_decide_rerun_rewrites_survivor_memory_without_duplication(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            session_dir = Path(temp_dir_name) / "demo-session"
            session_dir.mkdir()
            (session_dir / "00-brief.md").write_text(
                "# Ideation Brief\n\n## Goal\n- Turn messy notes into a shortlist.\n\n## Constraints\n- Must stay lightweight.\n"
            )
            ideas_path = session_dir / "09-idea-bank.md"
            ideas_path.write_text(
                "# Idea Bank\n\n## Raw Ideas\n- ID: I1\n  Idea: Keep the original quote visible.\n"
            )
            (session_dir / "18-tradeoff-seeds.md").write_text(
                "# Tradeoff Seeds\n\n- speed of synthesis | trust in interpretation | summaries hide the source quote | time to next action\n"
            )

            first = run_command(["bash", str(RUN_SESSION_SCRIPT), str(session_dir), "--budget", "low"])
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)

            ideas_path.write_text(
                "# Idea Bank\n\n## Raw Ideas\n- ID: I1\n  Idea: Keep the original quote visible beside the recommendation.\n"
            )
            second = run_command(["bash", str(RUN_SESSION_SCRIPT), str(session_dir), "--budget", "low"])
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)

            memory_path = session_dir.parent / ".compound-ideation" / "projects" / default_project_slug() / "memory.md"
            memory_text = memory_path.read_text(encoding=UTF8)
            self.assertEqual(memory_text.count("### Hypothesis H1"), 1)
            self.assertIn("Keep the original quote visible beside the recommendation", memory_text)

    def test_explicit_repeated_choices_update_user_profile(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            session_dir = Path(temp_dir_name) / "demo-session"
            profile_home = Path(temp_dir_name) / "profile-home"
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
            env = {"COMPOUND_IDEATION_PROFILE_HOME": str(profile_home)}

            first = run_command(
                [
                    "bash",
                    str(RUN_SESSION_SCRIPT),
                    str(session_dir),
                    "--budget",
                    "low",
                    "--synth-mode",
                    "deep",
                    "--parallel",
                    "auto",
                ],
                env=env,
            )
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)

            second = run_command(
                [
                    "bash",
                    str(RUN_SESSION_SCRIPT),
                    str(session_dir),
                    "--budget",
                    "low",
                    "--synth-mode",
                    "deep",
                    "--parallel",
                    "auto",
                ],
                env=env,
            )
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)

            profile_json = profile_home / "compound-ideation" / "profile.json"
            profile_md = profile_home / "compound-ideation" / "profile.md"
            self.assertTrue(profile_json.exists())
            self.assertTrue(profile_md.exists())
            profile_text = profile_md.read_text(encoding=UTF8)
            self.assertIn("budget: low (2)", profile_text)
            self.assertIn("synth-mode: deep (2)", profile_text)
            self.assertIn("parallel: auto (2)", profile_text)

    def test_repeated_preferences_can_be_reused_as_safe_defaults(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as temp_dir_name:
            session_dir = Path(temp_dir_name) / "demo-session"
            profile_home = Path(temp_dir_name) / "profile-home"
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
            env = {"COMPOUND_IDEATION_PROFILE_HOME": str(profile_home)}

            for _ in range(2):
                seeded = run_command(
                    [
                        "bash",
                        str(RUN_SESSION_SCRIPT),
                        str(session_dir),
                        "--budget",
                        "medium",
                        "--synth-mode",
                        "deep",
                        "--parallel",
                        "force",
                    ],
                    env=env,
                )
                self.assertEqual(seeded.returncode, 0, seeded.stdout + seeded.stderr)

            reused = run_command(["bash", str(RUN_SESSION_SCRIPT), str(session_dir)], env=env)
            self.assertEqual(reused.returncode, 0, reused.stdout + reused.stderr)
            self.assertIn("- budget: medium", reused.stdout)
            self.assertIn("- synth-mode: deep", reused.stdout)
            self.assertIn("- parallel: force", reused.stdout)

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
        self.assertTrue(PROJECT_MEMORY_SCRIPT.exists())
        self.assertTrue(USER_PROFILE_SCRIPT.exists())
        self.assertTrue(INFER_SHAPE_SCRIPT.exists())
        self.assertTrue(RESOLVE_DEFAULTS_SCRIPT.exists())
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
        plugin_readme_text = PLUGIN_README.read_text(encoding=UTF8)
        license_text = LICENSE_FILE.read_text(encoding=UTF8)
        gitignore_text = PLUGIN_GITIGNORE.read_text(encoding=UTF8)
        checklist_text = PUBLIC_RELEASE_CHECKLIST.read_text(encoding=UTF8)
        showcase_text = SHOWCASE_PACKET.read_text(encoding=UTF8)
        visual_strip_text = VISUAL_STRIP.read_text(encoding=UTF8)
        transcript_text = TRANSCRIPT.read_text(encoding=UTF8)
        before_after_text = BEFORE_AFTER.read_text(encoding=UTF8)
        cast_text = CAST_FILE.read_text(encoding=UTF8)
        prompt_recipes_text = PROMPT_RECIPES.read_text(encoding=UTF8)
        if IN_MONOREPO_LAYOUT:
            root_readme_text = ROOT_README.read_text(encoding=UTF8)
            self.assertIn("compound-ideation", root_readme_text)
            self.assertIn("say `ideate로 이 문제를 먼저 구조화해줘`", root_readme_text)
            self.assertNotIn("classick-compound-ideation", root_readme_text)
            self.assertNotIn("/Users/jhyuck/Classick/", root_readme_text)
            self.assertIn("say `compound-ideation로 이 메모를 bullet ideas로 발산해줘`", root_readme_text)
            self.assertIn("prompt-recipes.md", root_readme_text)
            self.assertIn("terminal-transcript.md", root_readme_text)
        self.assertIn("MIT License", license_text)
        self.assertIn("Permission is hereby granted", license_text)
        self.assertIn("ci-loop", plugin_readme_text)
        self.assertIn("ideate", plugin_readme_text)
        self.assertIn("compound-ideation", plugin_readme_text)
        self.assertNotIn("classick-compound-ideation", plugin_readme_text)
        self.assertNotIn("/Users/jhyuck/Classick/", plugin_readme_text)
        self.assertIn("If you only want one public trigger", plugin_readme_text)
        self.assertIn("You do not need to know `axis`, `tradeoff`, or `synth`", plugin_readme_text)
        self.assertIn("what phenomenon or problem", plugin_readme_text)
        self.assertIn("real deterministic execution path today", plugin_readme_text)
        self.assertIn("## What Files Actually Matter", plugin_readme_text)
        self.assertIn("examples/sessions/` = legacy or private-style examples", plugin_readme_text)
        self.assertIn("agents/*.md` = optional second-pass prompts", plugin_readme_text)
        self.assertIn("plan_parallel_mode.py", plugin_readme_text)
        self.assertIn("build_parallel_handoffs.py", plugin_readme_text)
        self.assertIn("merge_parallel_notes.py", plugin_readme_text)
        self.assertIn("update_project_memory.py", plugin_readme_text)
        self.assertIn("update_user_profile.py", plugin_readme_text)
        self.assertIn("infer_session_shape.py", plugin_readme_text)
        self.assertIn("resolve_user_defaults.py", plugin_readme_text)
        self.assertIn("--parallel auto", plugin_readme_text)
        self.assertIn("bash scripts/run-session.sh /path/to/my-session", plugin_readme_text)
        self.assertIn("follow the loop docs", plugin_readme_text)
        self.assertIn(".compound-ideation/projects/<project>/memory.md", plugin_readme_text)
        self.assertIn("$CODEX_HOME/compound-ideation/profile.md", plugin_readme_text)
        self.assertNotIn("tradeoff-analyst", plugin_readme_text)
        self.assertNotIn("synthesis-editor", plugin_readme_text)
        self.assertIn("License: [MIT](LICENSE)", plugin_readme_text)
        self.assertIn("## Install In Codex", plugin_readme_text)
        self.assertIn("install_to_codex.sh", plugin_readme_text)
        self.assertIn("uninstall_from_codex.sh", plugin_readme_text)
        self.assertIn("$compound-ideation", plugin_readme_text)
        self.assertIn("run-loop-strip.svg", plugin_readme_text)
        self.assertIn("prompt-recipes.md", plugin_readme_text)
        self.assertIn("terminal-transcript.md", plugin_readme_text)
        self.assertIn("PUBLIC_RELEASE_CHECKLIST.md", plugin_readme_text)
        self.assertIn("export-public-repo.sh", plugin_readme_text)
        self.assertIn("run-session.sh", plugin_readme_text)
        self.assertIn("audit_surface.py", plugin_readme_text)
        self.assertIn("__pycache__/", gitignore_text)
        self.assertIn("examples/sessions/", checklist_text)
        self.assertIn("Do Not Copy", checklist_text)
        self.assertIn("export-public-repo.sh", checklist_text)
        self.assertIn("run-session.sh", checklist_text)
        self.assertIn("## Applied Techniques", showcase_text)
        self.assertIn("## Hypotheses To Test", showcase_text)
        self.assertLess(
            showcase_text.index("## Hypotheses To Test"),
            showcase_text.index("## Strong Clusters"),
        )
        self.assertIn("Run the smallest useful version", showcase_text)
        self.assertNotIn("Prototype the thinnest version", showcase_text)
        self.assertIn("<svg", visual_strip_text)
        self.assertIn("compound-ideation", visual_strip_text)
        self.assertIn("Open the packet and start with H1", visual_strip_text)
        self.assertIn("## 2. Run The Deterministic Loop", transcript_text)
        self.assertIn("## The Useful Compression", before_after_text)
        self.assertIn('"version": 2', cast_text)
        self.assertIn("## Recipe 0: One Name Only", prompt_recipes_text)
        self.assertIn("ideate로 이 문제를 먼저 구조화해줘", prompt_recipes_text)
        self.assertIn("## Recipe 1: Low-Context Intake", prompt_recipes_text)
        self.assertIn("## Recipe 2: General Phenomenon To Hypotheses", prompt_recipes_text)
        self.assertIn("## Recipe 7: Real Parallel Second Opinions", prompt_recipes_text)

    def test_redteam_bundle_audit_passes(self) -> None:
        result = run_command(["python3", str(REDTEAM_SCRIPT)])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[PASS] skill bundle redteam checks passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
