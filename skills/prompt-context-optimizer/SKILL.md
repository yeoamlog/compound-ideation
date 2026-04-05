---
name: prompt-context-optimizer
description: Use when a prompt, brief, or markdown context packet needs iterative tightening so downstream ideation work receives sharper constraints, evidence, and evaluation signals with less noise.
---

# Prompt Context Optimizer

## Workflow

1. Run `scripts/optimize_context.py <markdown-file>`.
2. Apply the keep, tighten, and missing recommendations.
3. Re-run after each major rewrite until the file keeps constraints but loses fluff.
4. Use `../../agents/context-refiner.md` for an independent edit pass when the brief still feels mushy.

## Guardrails

- Compression must preserve decision leverage.
- Keep hard constraints, evidence, and tradeoffs.
- Remove repetition, slogans, and abstract filler first.

Read `references/optimization-loop.md` when you need the loop cadence.
