---
name: compound-synthesis
description: Use when a brief, clustered ideas, specificity notes, and tradeoff analysis must be compressed into a small number of testable hypotheses, cheap experiments, and failure signals. Also fits requests like synth or "이 shortlist를 가설로 압축해줘".
---

# Compound Synthesis

## Workflow

1. Bring together the brief, clustered ideas, specificity notes, and tradeoff canvas.
2. Run `scripts/render_compound_packet.py --brief <brief> --clusters <clusters> --tradeoffs <tradeoffs> [--specificity <file>] [--axes <axis-map>] [--mode standard|deep] [--top-k <n>]`.
3. Use `--budget low` when you need a compact top-k packet under a strict token budget.
4. Use `--top-k` when the output should not default to the budget's shortlist size.
4. Use `--mode deep` when the shortlist feels too shallow and you want one more bounded reasoning-and-critique pass.
5. Prefer the final `Hypotheses To Test` section over the full packet when deciding what to test next.
6. Use `../../agents/synthesis-editor.md` when you want an independent synthesis pass.

## When To Run It

- Run `compound-synthesis` after clustering and tradeoff work exist.
- Treat specificity and axis map inputs as optional pressure layers, not hard blockers.
- Avoid using this as the first move unless the user explicitly wants a rough compression pass.
- Use `deep` mode only after there is already a real shortlist worth interrogating.

## Guardrails

- Every surviving hypothesis needs a reason, a cheap test, and a failure signal.
- The final shortlist size should match the decision need; `2` is a good default, not a rule.
- In `deep` mode, add mechanism, strongest objection, and a clear decision trigger without replaying the whole hidden reasoning trace.
- Model failure broadly first, then emit only the 1-2 most informative failure signals per hypothesis.
- When an axis map exists, use it as pressure on the failure model instead of treating decomposition as a separate dead-end artifact.
- Preserve unresolved tensions instead of pretending the system is settled.
- Promote only the ideas that survive both specificity and tradeoff pressure.

Read `references/compound-rubric.md` when deciding what deserves preservation.
Read `references/artifact-contract.md` when aligning upstream artifacts to a token-budget-friendly schema.
