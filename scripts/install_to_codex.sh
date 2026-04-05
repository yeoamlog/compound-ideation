#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_SKILLS_DIR="${CODEX_HOME:-$HOME/.codex}/skills"

mkdir -p "$TARGET_SKILLS_DIR"

installed=0
skipped=0
for skill_dir in "$ROOT_DIR"/skills/*; do
  [ -d "$skill_dir" ] || continue
  skill_name="$(basename "$skill_dir")"
  target="$TARGET_SKILLS_DIR/$skill_name"
  if [[ -e "$target" && ! -L "$target" ]]; then
    echo "skipped $skill_name -> existing non-symlink at $target" >&2
    skipped=$((skipped + 1))
    continue
  fi
  if [[ -L "$target" && "$(readlink "$target")" != "$skill_dir" ]]; then
    echo "skipped $skill_name -> existing link points elsewhere: $target" >&2
    skipped=$((skipped + 1))
    continue
  fi
  ln -sfn "$skill_dir" "$target"
  echo "linked $skill_name -> $skill_dir"
  installed=$((installed + 1))
done

echo
echo "Installed $installed skill links into $TARGET_SKILLS_DIR"
if (( skipped > 0 )); then
  echo "Skipped $skipped conflicting skill links."
fi
echo "Restart Codex sessions to refresh skill discovery."
