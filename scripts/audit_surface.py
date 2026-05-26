#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]

CORE_DOCS = {
    Path("README.md"),
    Path("PUBLIC_RELEASE_CHECKLIST.md"),
    Path("skills/compound-ideation/SKILL.md"),
    Path("skills/compound-ideation-loop/SKILL.md"),
    Path("skills/compound-synthesis/SKILL.md"),
    Path("skills/ideation-intake/SKILL.md"),
    Path("skills/problem-axis-decomposer/SKILL.md"),
    Path("skills/triz-tradeoff-finder/SKILL.md"),
    Path("skills/compound-ideation-loop/references/quick-trigger-guide.md"),
    Path("skills/compound-ideation-loop/references/pipeline.md"),
    Path("skills/compound-synthesis/references/artifact-contract.md"),
    Path("examples/prompt-recipes.md"),
}

ACTIVE_TEMPLATES = {
    Path("assets/ideation-brief-template.md"),
    Path("assets/idea-bank-template.md"),
    Path("assets/tradeoff-seeds-template.md"),
}


IGNORED_PARTS = {".git", ".pytest_cache", "__pycache__", ".compound-ideation"}


def classify(rel_path: Path) -> str:
    posix = rel_path.as_posix()

    if rel_path in CORE_DOCS:
        return "core_surface"
    if posix.startswith("agents/"):
        return "optional_prompts"
    if posix.startswith("examples/showcase/"):
        return "showcase_evidence"
    if posix.startswith("examples/sessions/"):
        return "legacy_examples"
    if posix.startswith("tests/fixtures/"):
        return "test_fixtures"
    if posix.startswith("assets/"):
        return "active_templates" if rel_path in ACTIVE_TEMPLATES else "inactive_templates"
    if posix.startswith("skills/") and posix.endswith("/SKILL.md"):
        return "advanced_skill_docs"
    if posix.startswith("skills/") and "/references/" in posix:
        return "advanced_reference_docs"
    return "uncategorized"


def build_report() -> dict[str, object]:
    files = sorted(
        path.relative_to(PLUGIN_ROOT)
        for path in PLUGIN_ROOT.rglob("*.md")
        if not any(part in IGNORED_PARTS for part in path.relative_to(PLUGIN_ROOT).parts)
    )
    categories: dict[str, list[str]] = {}
    for rel_path in files:
        category = classify(rel_path)
        categories.setdefault(category, []).append(rel_path.as_posix())

    counts = {category: len(paths) for category, paths in sorted(categories.items())}
    return {
        "total_markdown_files": len(files),
        "counts": counts,
        "categories": categories,
        "notes": {
            "core_surface_definition": "public entry docs and active operator-facing contracts",
            "optional_prompts_definition": "agent prompts that are not auto-run today",
            "legacy_examples_definition": "examples kept for history or private context, not the public product surface",
        },
    }


def print_human(report: dict[str, object]) -> None:
    counts: dict[str, int] = report["counts"]  # type: ignore[assignment]
    categories: dict[str, list[str]] = report["categories"]  # type: ignore[assignment]

    print("# Compound Ideation Surface Audit")
    print()
    print(f"- total markdown files: {report['total_markdown_files']}")
    for category, count in counts.items():
        print(f"- {category}: {count}")

    print()
    print("## Core Surface")
    for path in categories.get("core_surface", []):
        print(f"- {path}")

    print()
    print("## Optional Prompts")
    print("- These are prompt assets today, not auto-spawned workers.")
    for path in categories.get("optional_prompts", []):
        print(f"- {path}")

    print()
    print("## Legacy Or Non-Core")
    for category in ("legacy_examples", "inactive_templates", "advanced_reference_docs", "advanced_skill_docs", "test_fixtures"):
        paths = categories.get(category, [])
        if not paths:
            continue
        print(f"- {category}: {len(paths)}")

    uncategorized = categories.get("uncategorized", [])
    print()
    if uncategorized:
        print("## Uncategorized")
        for path in uncategorized:
            print(f"- {path}")
    else:
        print("## Uncategorized")
        print("- none")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit compound-ideation markdown surface and classify docs by role.")
    parser.add_argument("--json", action="store_true", help="emit the audit report as JSON")
    parser.add_argument(
        "--fail-on-uncategorized",
        action="store_true",
        help="return a non-zero exit code if any markdown file is uncategorized",
    )
    args = parser.parse_args()

    report = build_report()
    if args.json:
        json.dump(report, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print_human(report)

    uncategorized = report["categories"].get("uncategorized", [])  # type: ignore[index]
    if args.fail_on_uncategorized and uncategorized:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
