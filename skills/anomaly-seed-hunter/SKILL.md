---
name: anomaly-seed-hunter
description: Use when evidence files, notes, or research contain low-frequency details, outliers, or odd phrases that should be harvested as seeds for more original ideas.
---

# Anomaly Seed Hunter

## Workflow

1. Run `scripts/find_anomaly_seeds.py <context-file>`.
2. Keep anomaly seeds that suggest a mechanism, not just a curiosity.
3. Feed the best seeds into `divergence-lens-explorer` or `idea-recombiner`.
4. Use `../../agents/anomaly-curator.md` when you want a manual pass.

## Guardrails

- Favor strange concrete details over broad themes.
- Preserve minority signals when they imply leverage.
- Tie every anomaly back to a hypothesis or design move.

Read `references/anomaly-prompts.md` when the source material feels too normalized.
