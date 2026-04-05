---
name: content-angle-forger
description: Use when one topic needs to be split into distinctive content angles, theses, hooks, and title seeds that feel sharper than generic educational content.
---

# Content Angle Forger

## Workflow

1. Start from one topic, claim, interview, or note cluster.
2. Run `scripts/build_content_angle_matrix.py "<topic>"`.
3. Use `anomaly-seed-hunter` and `specificity-distiller` if the angles feel interchangeable.
4. Use `../../agents/content-angle-editor.md` for a second pass.

## Guardrails

- Each angle should imply a different stance or reader payoff.
- Reward tension, anomaly, and operator detail.
- Do not confuse a topic label with an angle.

Read `references/content-prompt-pack-ko.md` for Korean prompt patterns.
