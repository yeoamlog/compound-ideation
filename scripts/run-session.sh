#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ "$(basename "$(dirname "$ROOT_DIR")")" == "plugins" ]]; then
  WORKSPACE_ROOT="$(cd "$ROOT_DIR/../.." && pwd)"
else
  WORKSPACE_ROOT="$ROOT_DIR"
fi
SESSION_DIR="."
PROJECT_OVERRIDE=""
BUDGET_OVERRIDE=""
SHAPE_OVERRIDE=""
SYNTH_MODE_OVERRIDE=""
TOP_K_OVERRIDE=""
SKIP_AXIS=0
PARALLEL_OVERRIDE=""

usage() {
  cat <<'EOF'
Usage:
  scripts/run-session.sh [session-dir] [--project <slug>] [--budget low|medium|high] [--shape auto|structure|explore|decide] [--synth-mode standard|deep] [--top-k <n>] [--skip-axis] [--parallel auto|off|force]

Expected files inside session-dir:
  - shape=auto: picks structure/explore/decide from the current session contents
  - shape=structure: 00-brief.md
  - shape=explore: 00-brief.md, 09-idea-bank.md
  - shape=decide: 00-brief.md, 09-idea-bank.md, 18-tradeoff-seeds.md

Outputs are written back into the same session-dir.
Project memory is written only for shape=decide.
EOF
}

slugify() {
  printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'
}

read_meta_field() {
  python3 -c '
from pathlib import Path
import json, sys
path = Path(sys.argv[1])
key = sys.argv[2]
if not path.exists():
    print("")
else:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print("")
    else:
        print(data.get(key, ""))
' "$1" "$2"
}

resolve_runtime_root() {
  python3 -c '
from pathlib import Path
import sys
session_dir = Path(sys.argv[1]).expanduser().resolve()
if session_dir.parent.name == "sessions" and session_dir.parent.parent.name == ".compound-ideation":
    print(session_dir.parent.parent)
elif session_dir.parent.name == "sessions":
    print(session_dir.parent.parent / ".compound-ideation")
else:
    print(session_dir.parent / ".compound-ideation")
' "$1"
}

read_json_value() {
  local json_payload="$1"
  shift
  python3 -c '
import json, sys
payload = json.loads(sys.argv[1]) if sys.argv[1] else {}
value = payload
for key in sys.argv[2:]:
    if not isinstance(value, dict):
        print("")
        break
    value = value.get(key, "")
else:
    print(value if not isinstance(value, dict) else "")
' "$json_payload" "$@"
}

POSITIONAL=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --project)
      PROJECT_OVERRIDE="$2"
      shift 2
      ;;
    --budget)
      BUDGET_OVERRIDE="$2"
      shift 2
      ;;
    --shape)
      SHAPE_OVERRIDE="$2"
      shift 2
      ;;
    --synth-mode)
      SYNTH_MODE_OVERRIDE="$2"
      shift 2
      ;;
    --top-k)
      TOP_K_OVERRIDE="$2"
      shift 2
      ;;
    --skip-axis)
      SKIP_AXIS=1
      shift
      ;;
    --parallel)
      PARALLEL_OVERRIDE="$2"
      shift 2
      ;;
    --*)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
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
SESSION_META_FILE="$SESSION_DIR/.compound-session.json"
SHAPE="${SHAPE_OVERRIDE:-auto}"
EXPLICIT_PROJECT=0
EXPLICIT_SHAPE=0
EXPLICIT_BUDGET=0
EXPLICIT_SYNTH_MODE=0
EXPLICIT_PARALLEL=0

if [[ -n "$PROJECT_OVERRIDE" ]]; then
  EXPLICIT_PROJECT=1
fi
if [[ -n "$SHAPE_OVERRIDE" ]]; then
  EXPLICIT_SHAPE=1
fi
if [[ -n "$BUDGET_OVERRIDE" ]]; then
  EXPLICIT_BUDGET=1
fi
if [[ -n "$SYNTH_MODE_OVERRIDE" ]]; then
  EXPLICIT_SYNTH_MODE=1
fi
if [[ -n "$PARALLEL_OVERRIDE" ]]; then
  EXPLICIT_PARALLEL=1
fi

missing=()
case "$SHAPE" in
  auto|structure)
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

META_PROJECT=""
META_RUNTIME_ROOT=""
if [[ -f "$SESSION_META_FILE" ]]; then
  META_PROJECT="$(read_meta_field "$SESSION_META_FILE" "project")"
  META_RUNTIME_ROOT="$(read_meta_field "$SESSION_META_FILE" "runtime_root")"
fi

PROJECT_SLUG="$(slugify "${PROJECT_OVERRIDE:-${META_PROJECT:-$(basename "$WORKSPACE_ROOT")}}")"
if [[ -z "$PROJECT_SLUG" ]]; then
  PROJECT_SLUG="project"
fi
RUNTIME_ROOT="${META_RUNTIME_ROOT:-$(resolve_runtime_root "$SESSION_DIR")}"

if [[ "$SHAPE" == "auto" ]]; then
  SHAPE="$(
    python3 -B "$ROOT_DIR/scripts/infer_session_shape.py" \
      --ideas "$IDEAS" \
      --tradeoff-seeds "$TRADEOFFS"
  )"
fi

PROFILE_DEFAULTS_JSON="$(
  python3 -B "$ROOT_DIR/scripts/resolve_user_defaults.py" \
    --fallback-home "$RUNTIME_ROOT" \
    --json
)"
DEFAULT_BUDGET="$(read_json_value "$PROFILE_DEFAULTS_JSON" defaults budget)"
DEFAULT_SYNTH_MODE="$(read_json_value "$PROFILE_DEFAULTS_JSON" defaults synth_mode)"
DEFAULT_PARALLEL="$(read_json_value "$PROFILE_DEFAULTS_JSON" defaults parallel)"

FINAL_BUDGET="${BUDGET_OVERRIDE:-${DEFAULT_BUDGET:-low}}"
FINAL_SYNTH_MODE="${SYNTH_MODE_OVERRIDE:-${DEFAULT_SYNTH_MODE:-standard}}"
FINAL_PARALLEL="${PARALLEL_OVERRIDE:-${DEFAULT_PARALLEL:-auto}}"

CMD=(
  bash
  "$ROOT_DIR/scripts/run-loop.sh"
  --brief "$BRIEF"
  --ideas "$IDEAS"
  --tradeoff-seeds "$TRADEOFFS"
  --out-dir "$SESSION_DIR"
  --project "$PROJECT_SLUG"
  --runtime-root "$RUNTIME_ROOT"
  --session-dir "$SESSION_DIR"
  --budget "$FINAL_BUDGET"
  --shape "$SHAPE"
  --synth-mode "$FINAL_SYNTH_MODE"
  --parallel "$FINAL_PARALLEL"
  --explicit-project "$EXPLICIT_PROJECT"
  --explicit-shape "$EXPLICIT_SHAPE"
  --explicit-budget "$EXPLICIT_BUDGET"
  --explicit-synth-mode "$EXPLICIT_SYNTH_MODE"
  --explicit-parallel "$EXPLICIT_PARALLEL"
)

if [[ -n "$TOP_K_OVERRIDE" ]]; then
  CMD+=(--top-k "$TOP_K_OVERRIDE")
fi
if [[ $SKIP_AXIS -eq 1 ]]; then
  CMD+=(--skip-axis)
fi

exec "${CMD[@]}"
