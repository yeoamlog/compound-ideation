---
name: compound-ideation
description: Use when the user wants to think through, structure, brainstorm, pressure-test, or validate a phenomenon, problem, note pile, or idea space without needing to know internal skill names. Trigger on requests like "이 문제를 브레인스토밍해줘", "같이 생각해줘", "키워드만 정리해줘", "핵심 불렛포인트를 뽑아줘", "뭘 먼저 검증할지 좁혀줘", "이 현상을 검증 가능한 방향으로 좁혀줘", "compound-ideation 해줘", or "ideate로 해줘".
---

# Compound Ideation

This is the public front door for the bundle.
Use it when the user wants the whole process, not a specific sub-skill.

## Quick Name

- `ideate` -> short public handle for `compound-ideation`

## Default Behavior

If the user gives a phenomenon, problem, note pile, or messy idea field, treat it as:

1. `structure`: sharpen the brief and extract the core actors, tensions, and dimensions
2. `explore`: widen the search space with inversion, anomaly, lenses, clustering, and specificity
3. `pressure`: stress the candidate space with contradictions, TRIZ tradeoffs, and multiaxis pressure
4. `decide`: only then compress into a small number of bets, hypotheses, cheap tests, and failure signals

## User Experience Rules

- Do not make the user name `axis`, `tradeoff`, or `synth` unless they explicitly want stage-level control.
- If the user says a vague version of "brainstorm this" but still supplies the subject, route automatically.
- If the request is low-context, ask up to 3 short intake questions before choosing a stage:
  - what phenomenon/problem are we actually working on?
  - do you want `structure`, `explore`, or `decide` as the output shape?
  - what constraint matters most right now?
- If the problem is dense, multi-actor, or note-heavy, prefer bounded parallel second passes instead of one long monologue.
- Keep the front door focused on intake, the path, and the output shape; leave handoff mechanics to the loop docs.
- If the request names no output shape, choose one automatically:
  - thin context -> start in `structure`
  - messy notes or raw ideation -> default to `explore`
  - prioritization, testing, or validation -> default to `decide`
- `decide` is the only shape that should promote survivors into private project memory.
- `structure` and `explore` should leave detailed session artifacts without touching long-lived memory.
- Repeated explicit choices can update a tiny user profile; do not treat one-off behavior as a stable preference.
- Deterministic session runs should auto-route from current session contents before asking the user to name a stage.
- Safe default reuse should be conservative: only repeated explicit preferences may influence budget, synth mode, or parallel mode.
- If the user asks for more depth, stronger objections, or a deeper second pass, prefer `synth deep`.
- If the user only says `해줘` with no subject at all, ask one clarification question.
- Before doing substantial work, briefly tell the user the path you are taking, for example: `structure -> explore -> pressure -> decide`.
- When parallel passes are selected, tell the user the bounded path and the kinds of second opinions you are using.
- If the user explicitly asks for parallel analysis, multiple viewpoints, or second opinions, keep the second-pass plan bounded and the deterministic core authoritative.

## Public Trigger Examples

- `ideate로 이 문제를 먼저 구조화해줘. actor, tension, unknown만 뽑아줘`
- `이 문제를 한 문단으로 정리하고 핵심 키워드만 추려줘`
- `compound-ideation로 이 메모 뭉치를 명확한 불렛포인트 아이디어로 발산해줘`
- `이 문제를 여러 관점으로 넓혀서 아이디어 후보를 뽑아줘`
- `이 현상을 그냥 브레인스토밍하지 말고 뭘 먼저 검증할지 좁혀줘`
- `이 메모 뭉치를 같이 생각해서 다음 실험만 추려줘`
- `이 문제를 깊게 생각해서 strongest objection과 cheapest test까지 붙여줘`

## Advanced Handles

Only introduce these when the user asks for fine control:

- `ci-loop` = backend orchestrator
- `axis` = comparison dimensions
- `tradeoff` = contradiction pressure
- `synth` = final compression

Read `../compound-ideation-loop/SKILL.md` when you need the backend sequence.
Read `../compound-synthesis/SKILL.md` when the task is mainly final compression.
