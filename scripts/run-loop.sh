#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

usage() {
  cat <<'EOF'
Usage:
  scripts/run-loop.sh --brief <brief.md> --ideas <ideas.md> --tradeoff-seeds <tradeoffs.md> [--out-dir <dir>] [--budget low|medium|high] [--shape structure|explore|decide] [--synth-mode standard|deep] [--top-k <n>] [--objective <text>] [--skip-axis] [--parallel auto|off|force]

Runs the deterministic core path:
  structure -> explore -> pressure -> decide
  structure = brief framing + axis
  explore = invert + anomaly + lenses + cluster + specificity
  pressure = TRIZ tradeoff scan
  decide = synthesis

Parallel behavior:
  --parallel auto  = emit a bounded second-pass plan only when the request is dense enough
  --parallel off   = keep the run fully single-threaded
  --parallel force = emit the strongest bounded parallel plan regardless of density
EOF
}

BRIEF=""
IDEAS=""
TRADEOFF_SEEDS=""
OUT_DIR=""
BUDGET="low"
SHAPE="decide"
SYNTH_MODE="standard"
TOP_K=""
OBJECTIVE=""
SKIP_AXIS=0
PARALLEL_MODE="auto"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --brief)
      BRIEF="$2"
      shift 2
      ;;
    --ideas)
      IDEAS="$2"
      shift 2
      ;;
    --tradeoff-seeds)
      TRADEOFF_SEEDS="$2"
      shift 2
      ;;
    --out-dir)
      OUT_DIR="$2"
      shift 2
      ;;
    --budget)
      BUDGET="$2"
      shift 2
      ;;
    --shape)
      SHAPE="$2"
      shift 2
      ;;
    --synth-mode)
      SYNTH_MODE="$2"
      shift 2
      ;;
    --top-k)
      TOP_K="$2"
      shift 2
      ;;
    --objective)
      OBJECTIVE="$2"
      shift 2
      ;;
    --skip-axis)
      SKIP_AXIS=1
      shift
      ;;
    --parallel)
      PARALLEL_MODE="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ -z "$BRIEF" ]]; then
  usage >&2
  exit 1
fi

if [[ -z "$OUT_DIR" ]]; then
  OUT_DIR="$(dirname "$BRIEF")/loop-output"
fi

case "$SHAPE" in
  structure)
    ;;
  explore)
    if [[ -z "$IDEAS" ]]; then
      echo "--shape explore requires --ideas." >&2
      exit 1
    fi
    ;;
  decide)
    if [[ -z "$IDEAS" || -z "$TRADEOFF_SEEDS" ]]; then
      echo "--shape decide requires --ideas and --tradeoff-seeds." >&2
      exit 1
    fi
    ;;
  *)
    echo "Unknown shape: $SHAPE" >&2
    usage >&2
    exit 1
    ;;
esac

mkdir -p "$OUT_DIR"
PARALLEL_PLAN_JSON_FILE="$OUT_DIR/.parallel-plan.json"
SUMMARY_FILE="$OUT_DIR/04-stage-summary.md"

APPLIED_TECHNIQUES=("structure::brief framing")

AXIS_FILE="$OUT_DIR/05-axis-map.md"
PARALLEL_PLAN_FILE="$OUT_DIR/04-parallel-plan.md"
PARALLEL_HANDOFFS_FILE="$OUT_DIR/04-parallel-handoffs.md"
PARALLEL_NOTES_DIR="$OUT_DIR/04-parallel-notes"
INVERT_FILE="$OUT_DIR/06-assumption-inversions.md"
ANOMALY_FILE="$OUT_DIR/07-anomaly-seeds.md"
LENS_FILE="$OUT_DIR/08-lens-grid.md"
CLUSTERS_FILE="$OUT_DIR/10-clusters.md"
SPECIFICITY_FILE="$OUT_DIR/15-specificity.md"
TRADEOFF_FILE="$OUT_DIR/20-tradeoffs.md"
PACKET_FILE="$OUT_DIR/30-compound-packet.md"
STAGE_LABEL=""

write_stage_summary() {
  local summary_shape="$1"
  local stage_label="$2"
  local next_step="$3"
  local packet_state="$4"
  {
    printf '%s\n' "# Loop Run Complete"
    printf '%s\n' "- output-dir: $OUT_DIR"
    printf '%s\n' "- shape: $summary_shape"
    printf '%s\n' "- stages: $stage_label"
    printf '%s\n' "- next-step: $next_step"
    if [[ $SKIP_AXIS -eq 0 && -f "$AXIS_FILE" ]]; then
      printf '%s\n' "- axis-map: $AXIS_FILE"
    elif [[ $SKIP_AXIS -ne 0 ]]; then
      printf '%s\n' "- axis-map: skipped"
    fi
    if [[ -f "$INVERT_FILE" ]]; then
      printf '%s\n' "- inversions: $INVERT_FILE"
    fi
    if [[ -f "$ANOMALY_FILE" ]]; then
      printf '%s\n' "- anomalies: $ANOMALY_FILE"
    fi
    if [[ -f "$LENS_FILE" ]]; then
      printf '%s\n' "- lenses: $LENS_FILE"
    fi
    if [[ -f "$CLUSTERS_FILE" ]]; then
      printf '%s\n' "- clusters: $CLUSTERS_FILE"
    fi
    if [[ -f "$SPECIFICITY_FILE" ]]; then
      printf '%s\n' "- specificity: $SPECIFICITY_FILE"
    fi
    if [[ -f "$TRADEOFF_FILE" ]]; then
      printf '%s\n' "- tradeoffs: $TRADEOFF_FILE"
    fi
    printf '%s\n' "- packet: $packet_state"
  } > "$SUMMARY_FILE"
}

clear_downstream_outputs() {
  local shape="$1"
  case "$shape" in
    structure)
      rm -f "$PARALLEL_PLAN_JSON_FILE" "$PARALLEL_PLAN_FILE" "$PARALLEL_HANDOFFS_FILE" \
        "$INVERT_FILE" "$ANOMALY_FILE" "$LENS_FILE" "$CLUSTERS_FILE" "$SPECIFICITY_FILE" \
        "$TRADEOFF_FILE" "$PACKET_FILE"
      rm -rf "$PARALLEL_NOTES_DIR"
      ;;
    explore)
      rm -f "$PARALLEL_PLAN_JSON_FILE" "$PARALLEL_PLAN_FILE" "$PARALLEL_HANDOFFS_FILE" \
        "$TRADEOFF_FILE" "$PACKET_FILE"
      rm -rf "$PARALLEL_NOTES_DIR"
      ;;
  esac
}

if [[ -z "$OBJECTIVE" ]]; then
  OBJECTIVE="$(
    awk '
      BEGIN {in_goal=0}
      /^## Goal/ {in_goal=1; next}
      /^## / {if (in_goal) exit}
      in_goal && /^- / {sub(/^- /, ""); print; exit}
    ' "$BRIEF"
  )"
fi

if [[ $SKIP_AXIS -eq 0 ]]; then
  python3 -B "$ROOT_DIR/skills/problem-axis-decomposer/scripts/build_axis_map.py" "$BRIEF" > "$AXIS_FILE"
  APPLIED_TECHNIQUES+=("structure::axis decomposition" "pressure::multiaxis pressure mapping")
fi

if [[ "$SHAPE" == "structure" ]]; then
  STAGE_LABEL="structure"
  clear_downstream_outputs "structure"
  write_stage_summary "structure" "$STAGE_LABEL" "Move to explore when you want concrete bullet ideas and lenses." "not generated"
  printf '%s\n' "# Loop Run Complete"
  printf '%s\n' "- output-dir: $OUT_DIR"
  printf '%s\n' "- shape: structure"
  printf '%s\n' "- stages: structure"
  printf '%s\n' "- summary: $SUMMARY_FILE"
  printf '%s\n' "- axis-map: $AXIS_FILE"
  printf '%s\n' "- packet: not generated"
  exit 0
fi

python3 -B "$ROOT_DIR/skills/assumption-inverter/scripts/invert_assumptions.py" "$BRIEF" > "$INVERT_FILE"
python3 -B "$ROOT_DIR/skills/anomaly-seed-hunter/scripts/find_anomaly_seeds.py" "$BRIEF" > "$ANOMALY_FILE"
APPLIED_TECHNIQUES+=("explore::assumption inversion" "explore::anomaly harvesting")

if [[ -n "$OBJECTIVE" ]]; then
  python3 -B "$ROOT_DIR/skills/divergence-lens-explorer/scripts/make_lens_grid.py" "$OBJECTIVE" > "$LENS_FILE"
  APPLIED_TECHNIQUES+=("explore::lens divergence")
fi

python3 -B "$ROOT_DIR/skills/idea-clusterer/scripts/cluster_markdown_ideas.py" "$IDEAS" > "$CLUSTERS_FILE"
python3 -B "$ROOT_DIR/skills/specificity-distiller/scripts/extract_specificity.py" "$IDEAS" > "$SPECIFICITY_FILE"
APPLIED_TECHNIQUES+=(
  "explore::clustering"
  "explore::specificity distillation"
)

if [[ "$SHAPE" == "explore" ]]; then
  STAGE_LABEL="structure -> explore"
  clear_downstream_outputs "explore"
  write_stage_summary "explore" "$STAGE_LABEL" "Move to pressure/decide when you want contradictions and a shortlist." "not generated"
  printf '%s\n' "# Loop Run Complete"
  printf '%s\n' "- output-dir: $OUT_DIR"
  printf '%s\n' "- shape: explore"
  printf '%s\n' "- stages: structure -> explore"
  printf '%s\n' "- summary: $SUMMARY_FILE"
  printf '%s\n' "- axis-map: $AXIS_FILE"
  printf '%s\n' "- inversions: $INVERT_FILE"
  printf '%s\n' "- anomalies: $ANOMALY_FILE"
  if [[ -f "$LENS_FILE" ]]; then
    printf '%s\n' "- lenses: $LENS_FILE"
  fi
  printf '%s\n' "- clusters: $CLUSTERS_FILE"
  printf '%s\n' "- specificity: $SPECIFICITY_FILE"
  printf '%s\n' "- packet: not generated"
  exit 0
fi

python3 -B "$ROOT_DIR/scripts/plan_parallel_mode.py" \
  --json \
  --brief "$BRIEF" \
  --ideas "$IDEAS" \
  --tradeoff-seeds "$TRADEOFF_SEEDS" \
  --parallel "$PARALLEL_MODE" > "$PARALLEL_PLAN_JSON_FILE"

python3 -B "$ROOT_DIR/scripts/plan_parallel_mode.py" \
  --brief "$BRIEF" \
  --ideas "$IDEAS" \
  --tradeoff-seeds "$TRADEOFF_SEEDS" \
  --parallel "$PARALLEL_MODE" > "$PARALLEL_PLAN_FILE"

mkdir -p "$PARALLEL_NOTES_DIR"

python3 -B "$ROOT_DIR/scripts/build_parallel_handoffs.py" \
  --plan "$PARALLEL_PLAN_JSON_FILE" \
  --brief "$BRIEF" \
  --ideas "$IDEAS" \
  --tradeoff-seeds "$TRADEOFF_SEEDS" \
  --notes-dir "$PARALLEL_NOTES_DIR" > "$PARALLEL_HANDOFFS_FILE"

SELECTED_PARALLEL_MODE="$(
  awk -F': ' '/^- mode-selected: / {print $2; exit}' "$PARALLEL_PLAN_FILE"
)"
if [[ -z "$SELECTED_PARALLEL_MODE" ]]; then
  SELECTED_PARALLEL_MODE="off"
fi
if [[ "$SELECTED_PARALLEL_MODE" != "off" ]]; then
  APPLIED_TECHNIQUES+=("meta::contextual parallel planning")
fi

python3 -B "$ROOT_DIR/skills/triz-tradeoff-finder/scripts/build_tradeoff_canvas.py" "$TRADEOFF_SEEDS" > "$TRADEOFF_FILE"
APPLIED_TECHNIQUES+=(
  "pressure::TRIZ contradiction scan"
  "decide::shortlist scoring"
  "decide::hypothesis synthesis"
)
if [[ "$SYNTH_MODE" == "deep" ]]; then
  APPLIED_TECHNIQUES+=("decide::bounded critique")
fi

SYNTH_CMD=(
  python3
  -B
  "$ROOT_DIR/skills/compound-synthesis/scripts/render_compound_packet.py"
  --brief "$BRIEF"
  --clusters "$CLUSTERS_FILE"
  --tradeoffs "$TRADEOFF_FILE"
  --specificity "$SPECIFICITY_FILE"
  --budget "$BUDGET"
  --mode "$SYNTH_MODE"
)

if [[ -n "$TOP_K" ]]; then
  SYNTH_CMD+=(--top-k "$TOP_K")
fi

if [[ $SKIP_AXIS -eq 0 ]]; then
  SYNTH_CMD+=(--axes "$AXIS_FILE")
fi

for technique in "${APPLIED_TECHNIQUES[@]}"; do
  SYNTH_CMD+=(--applied-technique "$technique")
done

"${SYNTH_CMD[@]}" > "$PACKET_FILE"

STAGE_LABEL="structure -> explore -> pressure -> decide"
write_stage_summary "decide" "$STAGE_LABEL" "Open the packet and start from the decision summary." "$PACKET_FILE"

printf '%s\n' "# Loop Run Complete"
printf '%s\n' "- output-dir: $OUT_DIR"
printf '%s\n' "- shape: decide"
printf '%s\n' "- stages: structure -> explore -> pressure -> decide"
printf '%s\n' "- summary: $SUMMARY_FILE"
printf '%s\n' "- parallel-mode: $SELECTED_PARALLEL_MODE"
printf '%s\n' "- parallel-plan: $PARALLEL_PLAN_FILE"
printf '%s\n' "- parallel-handoffs: $PARALLEL_HANDOFFS_FILE"
printf '%s\n' "- parallel-notes-dir: $PARALLEL_NOTES_DIR"
if [[ -n "$TOP_K" ]]; then
  printf '%s\n' "- decide-top-k: $TOP_K"
fi
if [[ $SKIP_AXIS -eq 0 ]]; then
  printf '%s\n' "- axis-map: $AXIS_FILE"
fi
printf '%s\n' "- inversions: $INVERT_FILE"
printf '%s\n' "- anomalies: $ANOMALY_FILE"
if [[ -f "$LENS_FILE" ]]; then
  printf '%s\n' "- lenses: $LENS_FILE"
fi
printf '%s\n' "- clusters: $CLUSTERS_FILE"
printf '%s\n' "- specificity: $SPECIFICITY_FILE"
printf '%s\n' "- tradeoffs: $TRADEOFF_FILE"
printf '%s\n' "- packet: $PACKET_FILE"
