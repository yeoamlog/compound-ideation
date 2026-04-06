#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SESSION_DIR="."

usage() {
  cat <<'EOF'
Usage:
  scripts/run-session.sh [session-dir] [--budget low|medium|high] [--shape structure|explore|decide] [--synth-mode standard|deep] [--top-k <n>] [--skip-axis] [--parallel auto|off|force]

Expected files inside session-dir:
  - shape=structure: 00-brief.md
  - shape=explore: 00-brief.md, 09-idea-bank.md
  - shape=decide: 00-brief.md, 09-idea-bank.md, 18-tradeoff-seeds.md

Outputs are written back into the same session-dir.
EOF
}

ARGS=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --*)
      ARGS+=("$1")
      if [[ $# -gt 1 && "${2:-}" != --* ]]; then
        ARGS+=("$2")
        shift 2
      else
        shift
      fi
      ;;
    *)
      if [[ "$SESSION_DIR" != "." ]]; then
        echo "Only one session-dir may be provided." >&2
        usage >&2
        exit 1
      fi
      SESSION_DIR="$1"
      shift
      ;;
  esac
done

BRIEF="$SESSION_DIR/00-brief.md"
IDEAS="$SESSION_DIR/09-idea-bank.md"
TRADEOFFS="$SESSION_DIR/18-tradeoff-seeds.md"
SHAPE="decide"

for ((i=0; i<${#ARGS[@]}; i++)); do
  if [[ "${ARGS[$i]}" == "--shape" && $((i + 1)) -lt ${#ARGS[@]} ]]; then
    SHAPE="${ARGS[$((i + 1))]}"
  fi
done

missing=()
case "$SHAPE" in
  structure)
    for path in "$BRIEF"; do
      if [[ ! -f "$path" ]]; then
        missing+=("$path")
      fi
    done
    ;;
  explore)
    for path in "$BRIEF" "$IDEAS"; do
      if [[ ! -f "$path" ]]; then
        missing+=("$path")
      fi
    done
    ;;
  decide)
    for path in "$BRIEF" "$IDEAS" "$TRADEOFFS"; do
      if [[ ! -f "$path" ]]; then
        missing+=("$path")
      fi
    done
    ;;
  *)
    echo "Unknown shape: $SHAPE" >&2
    usage >&2
    exit 1
    ;;
esac

if (( ${#missing[@]} > 0 )); then
  echo "Session directory is missing required files for shape '$SHAPE':" >&2
  printf '  - %s\n' "${missing[@]}" >&2
  echo "Run scripts/start-session.sh first, or point to a valid session directory." >&2
  exit 1
fi

exec bash "$ROOT_DIR/scripts/run-loop.sh" \
  --brief "$BRIEF" \
  --ideas "$IDEAS" \
  --tradeoff-seeds "$TRADEOFFS" \
  --out-dir "$SESSION_DIR" \
  "${ARGS[@]}"
