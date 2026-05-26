#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path


PREFERENCE_THRESHOLD = 2


def preferred_profile_home() -> Path:
    override = os.environ.get("COMPOUND_IDEATION_PROFILE_HOME")
    if override:
        return Path(override).expanduser().resolve()
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        return Path(codex_home).expanduser().resolve()
    return (Path.home() / ".codex").resolve()


def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def update_counter(counter: dict[str, int], value: str, *, explicit: bool) -> dict[str, int]:
    if explicit and value:
        counter[value] = int(counter.get(value, 0)) + 1
    return counter


def top_preferences(counter: dict[str, int]) -> list[tuple[str, int]]:
    ranked = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    return [item for item in ranked if item[1] >= PREFERENCE_THRESHOLD]


def write_profile_markdown(path: Path, state: dict) -> None:
    explicit = state.get("explicit_preferences", {})
    lines = [
        "# Compound Ideation User Profile",
        "",
        f"- last-updated: {state.get('last_updated', '')}",
        f"- total-runs: {state.get('total_runs', 0)}",
        f"- explicit-runs: {state.get('explicit_runs', 0)}",
        f"- last-project: {state.get('last_project', '')}",
        f"- last-shape: {state.get('last_shape', '')}",
        "",
        "## Repeated Preferences",
    ]

    any_repeated = False
    for label, key in (
        ("shape", "shape"),
        ("budget", "budget"),
        ("synth-mode", "synth_mode"),
        ("parallel", "parallel"),
    ):
        repeated = top_preferences(explicit.get(key, {}))
        if not repeated:
            continue
        any_repeated = True
        joined = ", ".join(f"{value} ({count})" for value, count in repeated)
        lines.append(f"- {label}: {joined}")

    if not any_repeated:
        lines.append("- none yet; repeated explicit choices will appear here")

    recent_projects = state.get("recent_projects", [])
    lines.extend(["", "## Recent Projects"])
    if recent_projects:
        for project in recent_projects:
            lines.append(f"- {project}")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "## Notes",
            "- This profile learns only from explicit repeated choices.",
            "- Project facts stay in `.compound-ideation/projects/<project>/memory.md`.",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Update compound-ideation user profile from explicit runtime choices.")
    parser.add_argument("--project", required=True)
    parser.add_argument("--shape", required=True)
    parser.add_argument("--budget", required=True)
    parser.add_argument("--synth-mode", required=True)
    parser.add_argument("--parallel", required=True)
    parser.add_argument("--explicit-shape", action="store_true")
    parser.add_argument("--explicit-budget", action="store_true")
    parser.add_argument("--explicit-synth-mode", action="store_true")
    parser.add_argument("--explicit-parallel", action="store_true")
    parser.add_argument("--explicit-project", action="store_true")
    parser.add_argument("--fallback-home")
    args = parser.parse_args()

    preferred_root = preferred_profile_home() / "compound-ideation"
    fallback_root = None
    if args.fallback_home:
        fallback_root = Path(args.fallback_home).expanduser().resolve() / "user-profile"
    root = preferred_root
    profile_json_path = root / "profile.json"
    profile_md_path = root / "profile.md"

    state = load_json(profile_json_path)
    state.setdefault("version", 1)
    state["last_updated"] = now_iso()
    state["total_runs"] = int(state.get("total_runs", 0)) + 1
    explicit_any = any(
        (
            args.explicit_shape,
            args.explicit_budget,
            args.explicit_synth_mode,
            args.explicit_parallel,
            args.explicit_project,
        )
    )
    if explicit_any:
        state["explicit_runs"] = int(state.get("explicit_runs", 0)) + 1
    else:
        state.setdefault("explicit_runs", 0)
    state["last_project"] = args.project
    state["last_shape"] = args.shape

    recent_projects = list(state.get("recent_projects", []))
    if args.project in recent_projects:
        recent_projects.remove(args.project)
    recent_projects.insert(0, args.project)
    state["recent_projects"] = recent_projects[:5]

    explicit = state.setdefault(
        "explicit_preferences",
        {
            "shape": {},
            "budget": {},
            "synth_mode": {},
            "parallel": {},
            "project": {},
        },
    )
    update_counter(explicit.setdefault("shape", {}), args.shape, explicit=args.explicit_shape)
    update_counter(explicit.setdefault("budget", {}), args.budget, explicit=args.explicit_budget)
    update_counter(explicit.setdefault("synth_mode", {}), args.synth_mode, explicit=args.explicit_synth_mode)
    update_counter(explicit.setdefault("parallel", {}), args.parallel, explicit=args.explicit_parallel)
    update_counter(explicit.setdefault("project", {}), args.project, explicit=args.explicit_project)

    targets = [(profile_json_path, profile_md_path)]
    if fallback_root is not None:
        fallback_json = fallback_root / "profile.json"
        fallback_md = fallback_root / "profile.md"
        if fallback_json != profile_json_path:
            targets.append((fallback_json, fallback_md))

    last_error: Exception | None = None
    for json_path, md_path in targets:
        try:
            json_path.parent.mkdir(parents=True, exist_ok=True)
            json_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            write_profile_markdown(md_path, state)
            profile_md_path = md_path
            break
        except PermissionError as exc:
            last_error = exc
            continue
    else:
        if last_error is not None:
            raise last_error
    print(profile_md_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
