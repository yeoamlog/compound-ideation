---
name: compound-ideation-loop
description: Use when a phenomenon, problem, or observed pattern should move through structure, exploration, contradiction analysis, and synthesis into a small number of testable outputs instead of one generic brainstorming pass. Also fits requests like ci-loop, loop-help, or "가설로 줄여줘".
---

# Compound Ideation Loop

This is the thin orchestrator for the plugin.
Its job is to turn an observed phenomenon or problem into a small set of usable outputs: structure, bullets, or prioritized hypotheses depending on the stage.

## Quick Names

Use these short handles in conversation when the full skill names feel too heavy.

- `compound-ideation` -> public front door for the whole process
- `ideate` -> short public handle for `compound-ideation`
- `ci-loop` -> `compound-ideation-loop`
- `loop` -> casual shorthand for `compound-ideation-loop`
- `intake` -> `ideation-intake`
- `axis` -> `problem-axis-decomposer`
- `invert` -> `assumption-inverter`
- `anomaly` -> `anomaly-seed-hunter`
- `lenses` -> `divergence-lens-explorer`
- `cluster` -> `idea-clusterer`
- `specific` -> `specificity-distiller`
- `tradeoff` -> `triz-tradeoff-finder`
- `synth` -> `compound-synthesis`
- `startup`, `product`, `content` -> the three optional domain routes

## Trigger Hints

These are good user-facing ways to ask for the loop:

- `ideate로 이 문제를 먼저 구조화해줘`
- `compound-ideation로 이 메모 뭉치를 bullet ideas로 발산해줘`
- `이 현상을 그냥 브레인스토밍하지 말고 검증할 shortlist로 줄여줘`
- `ci-loop로 이 현상을 검증 가설 shortlist까지 밀어줘`
- `compound-ideation-loop로 이 현상을 검증 가능한 shortlist까지 밀어줘`
- `axis부터 열고 tradeoff랑 synth까지 가줘`
- `브레인스토밍 말고 검증 shortlist와 cheap test까지 정리해줘`
- `synth로 지금 나온 clusters, tradeoffs, specificity를 압축해줘`

## Help Call

- In conversation, ask for `ci-loop help`, `loop-help`, or `compound-ideation-loop help`.
- In terminal, run `../../scripts/skill-help.sh loop`.
- For a bundle-level audit, run `../../scripts/redteam_skill_bundle.py`.
- To create a fresh runtime session, run `../../scripts/start-session.sh <session-name>`.

## Sequence

1. Start a workspace with `../../scripts/start-session.sh <session-name>`.
   This creates only the input files for the deterministic loop, not prefilled output placeholders.
2. Run `ideation-intake` if the phenomenon, problem statement, or evidence packet is fuzzy.
3. Run `problem-axis-decomposer` to split the problem into recombinable dimensions.
4. Run `assumption-inverter` and `anomaly-seed-hunter` to open unusual search space before the interpretation collapses.
5. Run `divergence-lens-explorer` to generate orthogonal candidate explanations, interventions, or hypotheses.
6. Run `idea-clusterer`, `specificity-distiller`, and `idea-recombiner` to avoid generic themes and sharpen what is worth testing.
7. Run `triz-tradeoff-finder` to surface contradictions and force the shortlist to survive pressure.
8. Run `prompt-context-optimizer` whenever a context file becomes bloated.
9. Close with `compound-synthesis`, passing the axis map when available, and leave the session with a small number of hypotheses or bets plus cheap failure conditions.

The real session contract today is:

- inputs: `00-brief.md`, `09-idea-bank.md`, `18-tradeoff-seeds.md`
- generated outputs: `05-axis-map.md`, `06-assumption-inversions.md`, `07-anomaly-seeds.md`, `08-lens-grid.md`, `10-clusters.md`, `15-specificity.md`, `20-tradeoffs.md`, `30-compound-packet.md`

## When To Use What

- Use `axis` when the problem still feels flat, one-dimensional, or likely to hide an important comparison frame.
- Skip `axis` only for very small rough passes where the user explicitly wants speed over coverage.
- Use `synth` after you already have some structure: clusters, tradeoffs, specificity, or at minimum a non-trivial shortlist.
- Do not use `synth` as the first move unless the user explicitly wants a rough compression pass.

## Outcome

- Prefer a small number of testable outputs over long idea lists.
- Each surviving hypothesis should include a reason, a cheap test, and a failure signal.
- Treat domain skills like `startup-opportunity-framer` as optional routes, not the default center of gravity.

## Parallelism

- Start with `../../scripts/plan_parallel_mode.py` or `scripts/run-loop.sh --parallel auto` when the query feels dense, multi-actor, or note-heavy.
- Treat the parallel output as a bounded second-pass plan, not a signal to run every agent.
- Build compact sub-agent instructions with `../../scripts/build_parallel_handoffs.py` or by reading `04-parallel-handoffs.md`.
- Only spawn sub-agents when the user explicitly asks for parallel, multiple viewpoints, or second opinions.
- Prefer `tradeoff-analyst` as the first real worker and `synthesis-editor` as the second.
- Use `../../agents/axis-mapper.md` and `../../agents/assumption-breaker.md` early when the problem space feels flat or overloaded.
- Use `../../agents/divergence-scout.md` and `../../agents/anomaly-curator.md` when the search space is wide enough that one explore pass will collapse too early.
- Use `../../agents/tradeoff-analyst.md` once real contradictions are present.
- Use `../../agents/synthesis-editor.md` only after clustering and tradeoff work are stable.
- Keep the deterministic core authoritative. Merge second-pass outputs only at clustering, tradeoff, or synthesis boundaries.
- Do not fork the full thread by default. Pass only the brief slice, idea slice, tradeoff slice, and output contract that the handoff file names.

Read `references/pipeline.md` when you need the rationale behind the sequence.
Read `references/domain-routes.md` when the task is clearly startup, content, or product ideation after the core loop is already framed.
Read `references/quick-trigger-guide.md` when you want operator-facing wording, shortcuts, and operating rules.
Read `references/demo-scenarios.md` when you want concrete examples of when to use ci-loop versus synth.
Read `references/parallel-execution.md` when you want to convert the selected plan into real bounded sub-agent work.
