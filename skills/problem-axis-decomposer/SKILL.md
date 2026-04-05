---
name: problem-axis-decomposer
description: Use when a problem needs to be split into orthogonal dimensions such as actor, moment, resource, confidence, surface, and social layer before ideation begins. Also fits requests like axis or "이 문제를 축으로 나눠줘".
---

# Problem Axis Decomposer

## Workflow

1. Run `scripts/build_axis_map.py <brief-file>`.
2. Review the proposed axes and cut any that are not independent.
3. Expand thin axes before divergence work starts.
4. Use `../../agents/axis-mapper.md` for an independent decomposition pass.

## Guardrails

- An axis should change the search space, not just rename the same idea.
- Prefer 4 to 7 strong axes over long weak lists.
- Keep evaluation criteria separate from decomposition axes.

Read `references/dimension-taxonomy.md` when the problem feels one-dimensional.
