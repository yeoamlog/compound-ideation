#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"

removed=0
for skill_dir in "$ROOT_DIR"/skills/*; do
  [ -d "$skill_dir" ] || continue
  skill_name="$(basename "$skill_dir")"
  target="$TARGET_SKILLS_DIR/$skill_name"
  if [ -L "$target" ] && [ "$(readlink "$target")" = "$skill_dir" ]; then
    rm "$target"
    echo "removed $skill_name"
    removed=$((removed + 1))
  fi
done

echo
echo "Removed $removed skill links from $TARGET_SKILLS_DIR"
