#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path


PREFERENCE_THRESHOLD = 2


def preferred_profile_root() -> Path:
    override = os.environ.get("COMPOUND_IDEATION_PROFILE_HOME")
    if override:
        return Path(override).expanduser().resolve() / "compound-ideation"
    codex_home = os.environ.get("CODEX_HOME")
    if codex_home:
        return Path(codex_home).expanduser().resolve() / "compound-ideation"
    return (Path.home() / ".codex" / "compound-ideation").resolve()


def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def choose_preference(counter: dict[str, int]) -> tuple[str | None, int]:
    if not counter:
        return None, 0
    ranked = sorted(counter.items(), key=lambda item: (-int(item[1]), item[0]))
    top_value, top_count = ranked[0]
    if int(top_count) < PREFERENCE_THRESHOLD:
        return None, int(top_count)
    if len(ranked) > 1 and int(ranked[1][1]) == int(top_count):
        return None, int(top_count)
    return top_value, int(top_count)


def resolve_state_path(fallback_home: str | None) -> Path | None:
    preferred = preferred_profile_root() / "profile.json"
    if preferred.exists():
        return preferred
    if fallback_home:
        fallback = Path(fallback_home).expanduser().resolve() / "user-profile" / "profile.json"
        if fallback.exists():
            return fallback
    return preferred if preferred.exists() else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve safe default values from repeated explicit user choices.")
    parser.add_argument("--fallback-home")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    state_path = resolve_state_path(args.fallback_home)
    state = load_json(state_path) if state_path else {}
    explicit = state.get("explicit_preferences", {})

    defaults: dict[str, str] = {}
    evidence: dict[str, int] = {}
    for field in ("budget", "synth_mode", "parallel"):
        value, count = choose_preference(explicit.get(field, {}))
        if value:
            defaults[field] = value
            evidence[field] = count

    payload = {
        "source": str(state_path) if state_path else "",
        "defaults": defaults,
        "evidence": evidence,
    }
    if args.json:
        print(json.dumps(payload))
    else:
        for key, value in defaults.items():
            print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
