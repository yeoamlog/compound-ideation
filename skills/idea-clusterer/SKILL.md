---
name: idea-clusterer
description: Use when a large raw idea set needs grouping into strong themes, adjacency maps, and singleton outliers before selection or synthesis.
---

# Idea Clusterer

## Workflow

1. Put raw ideas in a markdown bullet list.
2. Run `scripts/cluster_markdown_ideas.py <ideas-file>`.
3. Keep singleton clusters visible when they carry novelty.
4. If you want an independent grouping pass, use `../../agents/cluster-cartographer.md`.

## Guardrails

- Name clusters by causal logic, not broad categories.
- Weakly related ideas should stay separate.
- Clustering is a structure step, not a ranking step.

Read `references/grouping-heuristics.md` when clusters feel fuzzy.
