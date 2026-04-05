---
name: triz-tradeoff-finder
description: Use when the central problem contains contradictions, competing constraints, or design tradeoffs that should be surfaced and decomposed with a TRIZ-style lens. Also fits requests like tradeoff or "모순을 먼저 드러내줘".
---

# TRIZ Tradeoff Finder

## Workflow

1. Capture each contradiction in the `improve | worsens | why | metric` format.
2. Run `scripts/build_tradeoff_canvas.py <tradeoff-file>`.
3. Use `../../agents/tradeoff-analyst.md` when you want an independent pass on the contradictions.

## Guardrails

- Keep each line atomic. One contradiction per line.
- Write what improves and what degrades in plain language.
- Prefer tensions that change architecture or user behavior over cosmetic tradeoffs.

Read `references/triz-contradictions.md` for decomposition patterns.
