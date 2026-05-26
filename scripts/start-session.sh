#!/usr/bin/env bash
set -euo pipefail

FORCE=0
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ "$(basename "$(dirname "$ROOT_DIR")")" == "plugins" ]]; then
  WORKSPACE_ROOT="$(cd "$ROOT_DIR/../.." && pwd)"
else
  WORKSPACE_ROOT="$ROOT_DIR"
fi

usage() {
  echo "Usage: $0 [--force] [--project <slug>] <session-name> [base-dir]" >&2
}

slugify() {
  printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'
}

resolve_abs_path() {
  python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).expanduser().resolve())' "$1"
}

resolve_runtime_root() {
  python3 -c '
from pathlib import Path
import sys
base = Path(sys.argv[1]).expanduser().resolve()
if base.name == "sessions" and base.parent.name == ".compound-ideation":
    print(base.parent)
elif base.name == "sessions":
    print(base.parent / ".compound-ideation")
elif base.name == ".compound-ideation":
    print(base)
else:
    print(base / ".compound-ideation")
' "$1"
}

PROJECT_OVERRIDE=""
POSITIONAL=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --force)
      FORCE=1
      shift
      ;;
    --project)
      PROJECT_OVERRIDE="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      POSITIONAL+=("$1")
      shift
      ;;
  esac
done

set -- "${POSITIONAL[@]}"
if [[ $# -lt 1 || $# -gt 2 ]]; then
  usage
  exit 1
fi

SESSION_NAME="$1"
DEFAULT_BASE_DIR="${COMPOUND_IDEATION_HOME:-${CLASSICK_COMPOUND_IDEATION_HOME:-$WORKSPACE_ROOT/.compound-ideation/sessions}}"
BASE_DIR="$(resolve_abs_path "${2:-$DEFAULT_BASE_DIR}")"
RUNTIME_ROOT="$(resolve_runtime_root "$BASE_DIR")"
PROJECT_SLUG="$(slugify "${PROJECT_OVERRIDE:-$(basename "$WORKSPACE_ROOT")}")"
if [[ -z "$PROJECT_SLUG" ]]; then
  PROJECT_SLUG="project"
fi
SESSION_DIR="$BASE_DIR/$SESSION_NAME"
SESSION_META_FILE="$SESSION_DIR/.compound-session.json"
SESSION_FILES=(
  "00-brief.md"
  "09-idea-bank.md"
  "18-tradeoff-seeds.md"
)

mkdir -p "$SESSION_DIR"

existing=()
for session_file in "${SESSION_FILES[@]}"; do
  if [[ -e "$SESSION_DIR/$session_file" ]]; then
    existing+=("$session_file")
  fi
done

if (( ${#existing[@]} > 0 && FORCE == 0 )); then
  echo "Refusing to overwrite an existing ideation session:" >&2
  echo "  $SESSION_DIR" >&2
  printf '  - %s\n' "${existing[@]}" >&2
  echo "Use a new session name or rerun with --force." >&2
  exit 1
fi

cp "$ROOT_DIR/assets/ideation-brief-template.md" "$SESSION_DIR/00-brief.md"
cp "$ROOT_DIR/assets/idea-bank-template.md" "$SESSION_DIR/09-idea-bank.md"
cp "$ROOT_DIR/assets/tradeoff-seeds-template.md" "$SESSION_DIR/18-tradeoff-seeds.md"
python3 -c '
from pathlib import Path
import json, sys
meta_path = Path(sys.argv[1])
payload = {
    "project": sys.argv[2],
    "runtime_root": sys.argv[3],
    "session_name": sys.argv[4],
}
meta_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
' "$SESSION_META_FILE" "$PROJECT_SLUG" "$RUNTIME_ROOT" "$SESSION_NAME"

echo "Created ideation session:"
echo "  $SESSION_DIR"
echo "Default runtime root:"
echo "  $RUNTIME_ROOT"
echo "Project slug:"
echo "  $PROJECT_SLUG"
echo "Project memory will live under:"
echo "  $RUNTIME_ROOT/projects/$PROJECT_SLUG"
echo
echo "Suggested flow:"
echo "  1. Fill 00-brief.md"
echo "  2. Capture raw ideas in 09-idea-bank.md"
echo "  3. Capture contradiction seeds in 18-tradeoff-seeds.md"
echo "  4. Run scripts/run-session.sh ."
echo "     - it auto-routes to structure/explore/decide from current session contents"
echo "     - repeated explicit choices can later personalize safe defaults"
echo "  5. For a stronger decision pass: scripts/run-session.sh . --budget low --synth-mode deep --parallel auto"
echo
echo "Generated outputs will appear as:"
echo "  - 05-axis-map.md"
echo "  - 06-assumption-inversions.md"
echo "  - 07-anomaly-seeds.md"
echo "  - 08-lens-grid.md"
echo "  - 10-clusters.md"
echo "  - 15-specificity.md"
echo "  - 20-tradeoffs.md"
echo "  - 30-compound-packet.md"
echo "  - .compound-ideation/projects/$PROJECT_SLUG/memory.md   # decide only"
