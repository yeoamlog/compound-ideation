---
name: product-concept-evolver
description: Use when a product idea needs to be refined into wedge user, key loop, trust layer, anti-feature, adoption friction, and experiment sequence instead of expanding into feature sprawl.
---

# Product Concept Evolver

## Workflow

1. Start from a product idea, feature cluster, or workflow problem.
2. Run `scripts/build_product_concept_sheet.py "<concept>"`.
3. Use `triz-tradeoff-finder` and `specificity-distiller` to sharpen the concept.
4. Use `../../agents/product-wedge-designer.md` for a second pass.

## Guardrails

- Remove scope until the wedge is obvious.
- Keep trust requirements and anti-features explicit.
- Prefer behavior loops over feature lists.

Read `references/product-prompt-pack-ko.md` for Korean prompt frames.
