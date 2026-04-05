#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

usage() {
  cat <<'EOF'
Usage:
  scripts/run-loop.sh --brief <brief.md> --ideas <ideas.md> --tradeoff-seeds <tradeoffs.md> [--out-dir <dir>] [--budget low|medium|high] [--synth-mode standard|deep] [--top-k <n>] [--objective <text>] [--skip-axis]

Runs the deterministic core path:
  structure -> explore -> pressure -> decide
  structure = brief framing + axis
  explore = invert + anomaly + lenses + cluster + specificity
  pressure = TRIZ tradeoff scan
  decide = synthesis
EOF
}

BRIEF=""
IDEAS=""
TRADEOFF_SEEDS=""
OUT_DIR=""
BUDGET="low"
SYNTH_MODE="standard"
TOP_K=""
OBJECTIVE=""
SKIP_AXIS=0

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

if [[ -z "$BRIEF" || -z "$IDEAS" || -z "$TRADEOFF_SEEDS" ]]; then
  usage >&2
  exit 1
fi

if [[ -z "$OUT_DIR" ]]; then
  OUT_DIR="$(dirname "$BRIEF")/loop-output"
fi

mkdir -p "$OUT_DIR"

APPLIED_TECHNIQUES=("structure::brief framing")

AXIS_FILE="$OUT_DIR/05-axis-map.md"
INVERT_FILE="$OUT_DIR/06-assumption-inversions.md"
ANOMALY_FILE="$OUT_DIR/07-anomaly-seeds.md"
LENS_FILE="$OUT_DIR/08-lens-grid.md"
CLUSTERS_FILE="$OUT_DIR/10-clusters.md"
SPECIFICITY_FILE="$OUT_DIR/15-specificity.md"
TRADEOFF_FILE="$OUT_DIR/20-tradeoffs.md"
PACKET_FILE="$OUT_DIR/30-compound-packet.md"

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

python3 -B "$ROOT_DIR/skills/assumption-inverter/scripts/invert_assumptions.py" "$BRIEF" > "$INVERT_FILE"
python3 -B "$ROOT_DIR/skills/anomaly-seed-hunter/scripts/find_anomaly_seeds.py" "$BRIEF" > "$ANOMALY_FILE"
APPLIED_TECHNIQUES+=("explore::assumption inversion" "explore::anomaly harvesting")

if [[ -n "$OBJECTIVE" ]]; then
  python3 -B "$ROOT_DIR/skills/divergence-lens-explorer/scripts/make_lens_grid.py" "$OBJECTIVE" > "$LENS_FILE"
  APPLIED_TECHNIQUES+=("explore::lens divergence")
fi

python3 -B "$ROOT_DIR/skills/idea-clusterer/scripts/cluster_markdown_ideas.py" "$IDEAS" > "$CLUSTERS_FILE"
python3 -B "$ROOT_DIR/skills/specificity-distiller/scripts/extract_specificity.py" "$IDEAS" > "$SPECIFICITY_FILE"
python3 -B "$ROOT_DIR/skills/triz-tradeoff-finder/scripts/build_tradeoff_canvas.py" "$TRADEOFF_SEEDS" > "$TRADEOFF_FILE"
APPLIED_TECHNIQUES+=(
  "explore::clustering"
  "explore::specificity distillation"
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

printf '%s\n' "# Loop Run Complete"
printf '%s\n' "- output-dir: $OUT_DIR"
printf '%s\n' "- stages: structure -> explore -> pressure -> decide"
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
