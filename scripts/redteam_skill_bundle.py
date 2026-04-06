#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
CORE_SKILLS = (
    "compound-ideation",
    "compound-ideation-loop",
    "compound-synthesis",
    "problem-axis-decomposer",
    "ideation-intake",
    "triz-tradeoff-finder",
)


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(command, capture_output=True, text=True, check=False, env=env)


def in_monorepo_layout() -> bool:
    return PLUGIN_ROOT.parent.name == "plugins"


def main() -> None:
    failures: list[str] = []
    warnings: list[str] = []

    plugin_json_path = PLUGIN_ROOT / ".codex-plugin" / "plugin.json"
    plugin_json = json.loads(plugin_json_path.read_text())
    license_path = PLUGIN_ROOT / "LICENSE"
    export_script = PLUGIN_ROOT / "scripts" / "export-public-repo.sh"
    run_session_script = PLUGIN_ROOT / "scripts" / "run-session.sh"
    surface_audit_script = PLUGIN_ROOT / "scripts" / "audit_surface.py"
    parallel_planner_script = PLUGIN_ROOT / "scripts" / "plan_parallel_mode.py"
    parallel_handoff_script = PLUGIN_ROOT / "scripts" / "build_parallel_handoffs.py"
    parallel_merge_script = PLUGIN_ROOT / "scripts" / "merge_parallel_notes.py"
    root_readme = PLUGIN_ROOT.parent.parent / "README.md" if in_monorepo_layout() else PLUGIN_ROOT / "README.md"
    plugin_readme = PLUGIN_ROOT / "README.md"
    plugin_gitignore = PLUGIN_ROOT / ".gitignore"
    public_release_checklist = PLUGIN_ROOT / "PUBLIC_RELEASE_CHECKLIST.md"
    showcase_packet = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "30-compound-packet.md"
    visual_strip_path = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "run-loop-strip.svg"
    transcript_path = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "terminal-transcript.md"
    before_after_path = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "before-after.md"
    cast_path = PLUGIN_ROOT / "examples" / "showcase" / "weekly-review" / "run-loop.cast"
    prompt_recipes_path = PLUGIN_ROOT / "examples" / "prompt-recipes.md"
    tradeoff_seed_template = PLUGIN_ROOT / "assets" / "tradeoff-seeds-template.md"

    if "[TODO:" in plugin_json_path.read_text():
        failures.append("plugin.json still contains TODO placeholders")
    if not str(plugin_json.get("repository", "")).startswith("https://github.com/"):
        failures.append("plugin.json repository is not set to a GitHub URL")
    if plugin_json.get("license") != "MIT":
        failures.append("plugin.json license is not set to MIT")
    if not license_path.exists():
        failures.append("plugin LICENSE file is missing")
    else:
        license_text = license_path.read_text()
        if "MIT License" not in license_text or "Permission is hereby granted" not in license_text:
            failures.append("plugin LICENSE file does not contain the expected MIT text")
    if not export_script.exists():
        failures.append("export-public-repo.sh is missing")
    if not run_session_script.exists():
        failures.append("run-session.sh is missing")
    if not surface_audit_script.exists():
        failures.append("audit_surface.py is missing")
    if not parallel_planner_script.exists():
        failures.append("plan_parallel_mode.py is missing")
    if not parallel_handoff_script.exists():
        failures.append("build_parallel_handoffs.py is missing")
    if not parallel_merge_script.exists():
        failures.append("merge_parallel_notes.py is missing")
    if in_monorepo_layout() and not root_readme.exists():
        failures.append("repo root README.md is missing")
    elif in_monorepo_layout():
        root_readme_text = root_readme.read_text()
        if "compound-ideation" not in root_readme_text:
            failures.append("repo root README.md does not expose the plugin landing surface")
        if "say `ideate로 이 문제를 먼저 구조화해줘`" not in root_readme_text:
            failures.append("repo root README.md is missing the ideate shorthand trigger")
        if "say `compound-ideation로 이 메모를 bullet ideas로 발산해줘`" not in root_readme_text:
            failures.append("repo root README.md is missing the simplest public trigger")
        if "classick-compound-ideation" in root_readme_text:
            failures.append("repo root README.md still contains the old plugin name")
        if "prompt-recipes.md" not in root_readme_text or "terminal-transcript.md" not in root_readme_text:
            failures.append("repo root README.md is missing proof-of-use links")
        if "/Users/jhyuck/Classick/" in root_readme_text:
            failures.append("repo root README.md still contains local absolute paths instead of GitHub-friendly relative links")
    if not plugin_readme.exists():
        failures.append("plugin README.md is missing")
    else:
        plugin_readme_text = plugin_readme.read_text()
        if "ci-loop" not in plugin_readme_text or "run-session.sh" not in plugin_readme_text:
            failures.append("plugin README.md is missing ci-loop or run-session guidance")
        if "ideate" not in plugin_readme_text:
            failures.append("plugin README.md is missing the ideate shorthand")
        if "If you only want one public trigger" not in plugin_readme_text:
            failures.append("plugin README.md is missing the one-name public trigger guidance")
        if "You do not need to know `axis`, `tradeoff`, or `synth`" not in plugin_readme_text:
            failures.append("plugin README.md is missing the beginner trigger contract")
        if "what phenomenon or problem" not in plugin_readme_text:
            failures.append("plugin README.md is missing the low-context intake contract")
        if "## What Files Actually Matter" not in plugin_readme_text:
            failures.append("plugin README.md is missing the maintainer-facing active-surface section")
        if "examples/sessions/" not in plugin_readme_text:
            failures.append("plugin README.md is missing the legacy example warning")
        if "plan_parallel_mode.py" not in plugin_readme_text or "--parallel auto" not in plugin_readme_text:
            failures.append("plugin README.md is missing the contextual parallel mode guidance")
        if "build_parallel_handoffs.py" not in plugin_readme_text:
            failures.append("plugin README.md is missing the parallel handoff builder guidance")
        if "merge_parallel_notes.py" not in plugin_readme_text:
            failures.append("plugin README.md is missing the parallel merge guidance")
        if "compound-ideation" not in plugin_readme_text:
            failures.append("plugin README.md does not expose the new plugin name")
        if "classick-compound-ideation" in plugin_readme_text:
            failures.append("plugin README.md still contains the old plugin name")
        if "terminal-transcript.md" not in plugin_readme_text or "prompt-recipes.md" not in plugin_readme_text:
            failures.append("plugin README.md is missing proof-of-use links")
        if "run-loop-strip.svg" not in plugin_readme_text:
            failures.append("plugin README.md is missing the visual proof-of-use strip")
        if "License: [MIT](LICENSE)" not in plugin_readme_text:
            failures.append("plugin README.md is missing the MIT license link")
        if "## Install In Codex" not in plugin_readme_text or "install_to_codex.sh" not in plugin_readme_text:
            failures.append("plugin README.md is missing the Codex install guide")
        if "uninstall_from_codex.sh" not in plugin_readme_text:
            failures.append("plugin README.md is missing the Codex uninstall note")
        if "$compound-ideation" not in plugin_readme_text:
            failures.append("plugin README.md is missing the explicit installed skill callout")
        if "PUBLIC_RELEASE_CHECKLIST.md" not in plugin_readme_text:
            failures.append("plugin README.md is missing the public release checklist link")
        if "audit_surface.py" not in plugin_readme_text:
            failures.append("plugin README.md is missing the surface audit command")
        if "/Users/jhyuck/Classick/" in plugin_readme_text:
            failures.append("plugin README.md still contains local absolute paths instead of GitHub-friendly relative links")
    if not plugin_gitignore.exists():
        failures.append("plugin .gitignore is missing")
    else:
        plugin_gitignore_text = plugin_gitignore.read_text()
        if "__pycache__/" not in plugin_gitignore_text or ".compound-ideation/" not in plugin_gitignore_text:
            failures.append("plugin .gitignore is missing runtime/cache ignore rules")
    if not public_release_checklist.exists():
        failures.append("PUBLIC_RELEASE_CHECKLIST.md is missing")
    else:
        checklist_text = public_release_checklist.read_text()
        if "Do Not Copy" not in checklist_text or "examples/sessions/" not in checklist_text:
            failures.append("PUBLIC_RELEASE_CHECKLIST.md is missing the public exclusion list")
        if "scripts/redteam_skill_bundle.py" not in checklist_text:
            failures.append("PUBLIC_RELEASE_CHECKLIST.md is missing the release validation commands")
    if not showcase_packet.exists():
        failures.append("showcase packet is missing from examples/showcase/weekly-review")
    else:
        showcase_text = showcase_packet.read_text()
        if "## Applied Techniques" not in showcase_text or "## Hypotheses To Test" not in showcase_text:
            failures.append("showcase packet does not contain the expected stage trace and synthesis output")
        if "Run the smallest useful version" not in showcase_text:
            failures.append("showcase packet is missing the polished cheap-test wording")
        if showcase_text.index("## Hypotheses To Test") > showcase_text.index("## Strong Clusters"):
            failures.append("showcase packet still buries the hypotheses after the supporting sections")
    if not visual_strip_path.exists():
        failures.append("showcase visual strip is missing")
    else:
        visual_strip_text = visual_strip_path.read_text()
        if "<svg" not in visual_strip_text or "compound-ideation" not in visual_strip_text:
            failures.append("showcase visual strip does not look like the expected proof-of-use asset")
    if not transcript_path.exists():
        failures.append("showcase terminal transcript is missing")
    elif "## 2. Run The Deterministic Loop" not in transcript_path.read_text():
        failures.append("showcase terminal transcript is missing the deterministic loop step")
    if not before_after_path.exists():
        failures.append("showcase before-after snapshot is missing")
    elif "## The Useful Compression" not in before_after_path.read_text():
        failures.append("showcase before-after snapshot is missing the compression section")
    if not cast_path.exists():
        failures.append("showcase run-loop.cast is missing")
    elif '"version": 2' not in cast_path.read_text():
        failures.append("showcase run-loop.cast is not a v2 cast file")
    if not prompt_recipes_path.exists():
        failures.append("prompt-recipes.md is missing")
    else:
        prompt_recipes_text = prompt_recipes_path.read_text()
        if "## Recipe 0: One Name Only" not in prompt_recipes_text:
            failures.append("prompt-recipes.md is missing the one-name recipe")
        if "ideate로 이 문제를 먼저 구조화해줘" not in prompt_recipes_text:
            failures.append("prompt-recipes.md is missing the ideate shorthand recipe")
        if "## Recipe 1: Low-Context Intake" not in prompt_recipes_text:
            failures.append("prompt-recipes.md is missing the low-context intake recipe")
        if "## Recipe 2: General Phenomenon To Hypotheses" not in prompt_recipes_text:
            failures.append("prompt-recipes.md is missing the general phenomenon recipe")
    if not tradeoff_seed_template.exists():
        failures.append("tradeoff-seeds-template.md is missing")

    for skill_name in CORE_SKILLS:
        openai_yaml = PLUGIN_ROOT / "skills" / skill_name / "agents" / "openai.yaml"
        if not openai_yaml.exists():
            failures.append(f"missing openai.yaml for {skill_name}")

    loop_skill = (PLUGIN_ROOT / "skills" / "compound-ideation-loop" / "SKILL.md").read_text()
    if "ci-loop" not in loop_skill or "loop-help" not in loop_skill:
        failures.append("compound-ideation-loop SKILL.md is missing the shorthand trigger surface")
    front_door_skill = (PLUGIN_ROOT / "skills" / "compound-ideation" / "SKILL.md").read_text()
    if "public front door" not in front_door_skill or "Do not make the user name `axis`, `tradeoff`, or `synth`" not in front_door_skill:
        failures.append("compound-ideation SKILL.md is missing the beginner front-door contract")
    if "`ideate` -> short public handle for `compound-ideation`" not in front_door_skill:
        failures.append("compound-ideation SKILL.md is missing the ideate shorthand")

    help_result = run(["bash", str(PLUGIN_ROOT / "scripts" / "skill-help.sh"), "loop"])
    if help_result.returncode != 0 or "ci-loop" not in help_result.stdout:
        failures.append("skill-help loop output is missing ci-loop guidance")
    if "scripts/run-session.sh" not in help_result.stdout:
        failures.append("skill-help loop output is missing the shorter session command")
    if "plan_parallel_mode.py" not in help_result.stdout:
        failures.append("skill-help loop output is missing the parallel planner")
    if "build_parallel_handoffs.py" not in help_result.stdout:
        failures.append("skill-help loop output is missing the parallel handoff builder")
    if "merge_parallel_notes.py" not in help_result.stdout:
        failures.append("skill-help loop output is missing the parallel merge helper")
    if "09-idea-bank.md" not in help_result.stdout or "18-tradeoff-seeds.md" not in help_result.stdout:
        failures.append("skill-help loop output is missing the current session input contract")
    front_door_help_result = run(["bash", str(PLUGIN_ROOT / "scripts" / "skill-help.sh"), "compound-ideation"])
    if front_door_help_result.returncode != 0 or "Compound Ideation Quick Start" not in front_door_help_result.stdout:
        failures.append("skill-help compound-ideation output is missing the beginner quick start")
    if "ideate로 이 문제를 먼저 구조화해줘" not in front_door_help_result.stdout:
        failures.append("skill-help compound-ideation output is missing the ideate shorthand")
    if "what phenomenon/problem are we working on?" not in front_door_help_result.stdout:
        failures.append("skill-help compound-ideation output is missing the low-context intake prompts")
    if 'pure "해줘" is too ambiguous' not in front_door_help_result.stdout:
        failures.append("skill-help compound-ideation output is missing the ambiguity rule")
    if "parallel하게 봐줘" not in front_door_help_result.stdout:
        failures.append("skill-help compound-ideation output is missing the bounded parallel wording")

    with tempfile.TemporaryDirectory() as temp_dir_name:
        session_root = Path(temp_dir_name) / "sessions"
        session_result = run(
            [
                "bash",
                str(PLUGIN_ROOT / "scripts" / "start-session.sh"),
                "demo-session",
                str(session_root),
            ]
        )
        if session_result.returncode != 0:
            failures.append(f"start-session.sh failed:\n{session_result.stdout}{session_result.stderr}")
        else:
            session_dir = session_root / "demo-session"
            expected_inputs = (
                "00-brief.md",
                "09-idea-bank.md",
                "18-tradeoff-seeds.md",
            )
            expected_absent = (
                "11-assumption-log.md",
                "20-tradeoff-canvas.md",
                "22-recombination-lab.md",
            )
            for filename in expected_inputs:
                if not (session_dir / filename).exists():
                    failures.append(f"start-session.sh did not scaffold {filename}")
            for filename in expected_absent:
                if (session_dir / filename).exists():
                    failures.append(f"start-session.sh still scaffolds legacy file {filename}")

    eval_result = run(["python3", "-B", str(PLUGIN_ROOT / "scripts" / "eval_skill_bundle.py")])
    if eval_result.returncode != 0:
        failures.append(f"eval harness failed:\n{eval_result.stdout}{eval_result.stderr}")

    surface_audit_result = run(
        [
            "python3",
            "-B",
            str(surface_audit_script),
            "--fail-on-uncategorized",
        ]
    )
    if surface_audit_result.returncode != 0:
        failures.append(f"surface audit failed:\n{surface_audit_result.stdout}{surface_audit_result.stderr}")

    fixture_root = PLUGIN_ROOT / "tests" / "fixtures" / "weekly-review"
    with tempfile.TemporaryDirectory() as temp_dir_name:
        out_dir = Path(temp_dir_name) / "run-loop"
        loop_result = run(
            [
                "bash",
                str(PLUGIN_ROOT / "scripts" / "run-loop.sh"),
                "--brief",
                str(fixture_root / "brief.md"),
                "--ideas",
                str(fixture_root / "ideas.md"),
                "--tradeoff-seeds",
                str(fixture_root / "raw-tradeoffs.md"),
                "--out-dir",
                str(out_dir),
                "--budget",
                "low",
            ]
        )
        if loop_result.returncode != 0:
            failures.append(f"run-loop.sh failed:\n{loop_result.stdout}{loop_result.stderr}")
        else:
            packet_path = out_dir / "30-compound-packet.md"
            parallel_plan_path = out_dir / "04-parallel-plan.md"
            parallel_handoff_path = out_dir / "04-parallel-handoffs.md"
            parallel_notes_dir = out_dir / "04-parallel-notes"
            if not parallel_plan_path.exists():
                failures.append("run-loop.sh did not emit 04-parallel-plan.md")
            elif "# Parallel Mode Plan" not in parallel_plan_path.read_text():
                failures.append("parallel plan artifact does not contain the expected header")
            if not parallel_handoff_path.exists():
                failures.append("run-loop.sh did not emit 04-parallel-handoffs.md")
            elif "# Parallel Agent Handoffs" not in parallel_handoff_path.read_text():
                failures.append("parallel handoff artifact does not contain the expected header")
            if not parallel_notes_dir.exists():
                failures.append("run-loop.sh did not create 04-parallel-notes/")
            if not packet_path.exists():
                failures.append("run-loop.sh did not emit 30-compound-packet.md")
            else:
                packet_text = packet_path.read_text()
                if "## Applied Techniques" not in packet_text or "## Hypotheses To Test" not in packet_text:
                    failures.append("run-loop packet is missing the trace or hypotheses section")

    pycache_dirs = list(PLUGIN_ROOT.glob("**/__pycache__"))
    if pycache_dirs:
        warnings.append(f"runtime caches still exist in-tree: {len(pycache_dirs)} __pycache__ directories")

    sessions_dir = PLUGIN_ROOT / "sessions"
    if sessions_dir.exists():
        failures.append("runtime sessions/ still lives inside the plugin tree")

    for failure in failures:
        print(f"[FAIL] {failure}")
    for warning in warnings:
        print(f"[WARN] {warning}")
    if not failures:
        print("[PASS] skill bundle redteam checks passed")

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
