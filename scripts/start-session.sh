#!/usr/bin/env bash
set -euo pipefail

FORCE=0

if [[ "${1:-}" == "--force" ]]; then
  FORCE=1
  shift
fi

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: $0 [--force] <session-name> [base-dir]" >&2
  exit 1
fi

SESSION_NAME="$1"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ "$(basename "$(dirname "$ROOT_DIR")")" == "plugins" ]]; then
  WORKSPACE_ROOT="$(cd "$ROOT_DIR/../.." && pwd)"
else
  WORKSPACE_ROOT="$ROOT_DIR"
fi
DEFAULT_BASE_DIR="${COMPOUND_IDEATION_HOME:-${CLASSICK_COMPOUND_IDEATION_HOME:-$WORKSPACE_ROOT/.compound-ideation/sessions}}"
BASE_DIR="${2:-$DEFAULT_BASE_DIR}"
SESSION_DIR="$BASE_DIR/$SESSION_NAME"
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

echo "Created ideation session:"
echo "  $SESSION_DIR"
echo "Default runtime root:"
echo "  $DEFAULT_BASE_DIR"
echo
echo "Suggested flow:"
echo "  1. Fill 00-brief.md"
echo "  2. Capture raw ideas in 09-idea-bank.md"
echo "  3. Capture contradiction seeds in 18-tradeoff-seeds.md"
echo "  4. Run scripts/run-loop.sh --brief 00-brief.md --ideas 09-idea-bank.md --tradeoff-seeds 18-tradeoff-seeds.md --out-dir ."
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
