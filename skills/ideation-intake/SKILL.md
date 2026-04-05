---
name: ideation-intake
description: Use when a request is too vague for productive ideation and needs a sharper brief with goals, constraints, anti-goals, tradeoffs, evidence, and evaluation axes. Also fits requests like intake or "브리프부터 정리해줘".
---

# Ideation Intake

Turn a loose request into a brief that downstream skills can actually use.

## Workflow

1. Capture or rewrite the brief into the shape used by `../../assets/ideation-brief-template.md`.
2. Force concrete entries for constraints, anti-goals, and evaluation axes.
3. If the source material is long or repetitive, run `../prompt-context-optimizer/scripts/optimize_context.py <file>` before finalizing the brief.

## Guardrails

- A brief is incomplete until it names what success and failure look like.
- Preserve tension. Do not "clean up" tradeoffs into fake certainty.
- If evidence is absent, mark that gap explicitly rather than inventing confidence.

Read `references/contract-fields.md` when you need a quick checklist.
