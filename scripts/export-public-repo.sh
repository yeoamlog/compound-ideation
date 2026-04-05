#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST_DIR="${1:-}"

usage() {
  cat <<'EOF'
Usage:
  scripts/export-public-repo.sh /absolute/or/relative/path/to/compound-ideation

Copies a public-safe standalone repo tree for compound-ideation.
Excluded automatically:
  - examples/sessions/
  - __pycache__/
  - *.pyc, *.pyo
  - .compound-ideation/
  - .DS_Store
EOF
}

if [[ -z "$DEST_DIR" ]]; then
  usage >&2
  exit 1
fi

if [[ -e "$DEST_DIR" ]] && [[ -n "$(find "$DEST_DIR" -mindepth 1 -maxdepth 1 -print -quit 2>/dev/null)" ]]; then
  echo "Refusing to export into a non-empty directory: $DEST_DIR" >&2
  exit 1
fi

mkdir -p "$DEST_DIR"

rsync -a \
  --exclude='examples/sessions/' \
  --exclude='__pycache__/' \
  --exclude='*.pyc' \
  --exclude='*.pyo' \
  --exclude='.compound-ideation/' \
  --exclude='.DS_Store' \
  "$ROOT_DIR"/ \
  "$DEST_DIR"/

printf '%s\n' "# Public Export Complete"
printf '%s\n' "- source: $ROOT_DIR"
printf '%s\n' "- destination: $DEST_DIR"
printf '%s\n' "- excluded: examples/sessions, __pycache__, *.pyc, *.pyo, .compound-ideation"
