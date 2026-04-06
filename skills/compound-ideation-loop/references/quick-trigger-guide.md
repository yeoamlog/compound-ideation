# Quick Trigger Guide

This guide is for operators who want simple wording instead of the full skill names.

## If You Remember One Name

- `compound-ideation` = the public front door for the whole process
- `ideate` = the short public handle for `compound-ideation`
- You do not need to say `axis`, `tradeoff`, or `synth` to get the full loop.
- Pure `해줘` is still too ambiguous by itself, but `이 문제를 같이 생각해줘`, `키워드만 정리해줘`, or `뭘 먼저 검증할지 좁혀줘` is enough.
- If the context is too thin, the front door should ask 3 short intake questions before choosing a stage.

## Auto Route

- `structure` = clarify the problem, actors, tensions, and keywords
- `explore` = brainstorm across multiple lenses and keep the bullets concrete
- `pressure` = force contradictions, tradeoffs, and multiaxis pressure into the shortlist
- `decide` = compress the work into a small number of bets, hypotheses, tests, and failure signals

When the user does not name a stage:

- low-context -> start with `structure`
- messy note pile -> default to `explore`
- prioritization / testing / validation -> default to `decide`

## Short Handles

- `compound-ideation` = public front door
- `ideate` = short public front door
- `ci-loop` = the general orchestrator
- `loop` = casual shorthand for the general orchestrator
- `intake` = sharpen the brief
- `axis` = split the problem into comparison dimensions
- `invert` = break default assumptions
- `anomaly` = keep strange but promising details alive
- `lenses` = fan out across different perspectives
- `cluster` = group the raw idea field
- `specific` = make promising ideas less generic
- `tradeoff` = surface contradictions
- `synth` = compress the work into a small number of hypotheses, cheap tests, and failure signals
- `synth deep` = run one more bounded reasoning-and-critique pass on the shortlist

## What To Say

- `ideate로 이 문제를 먼저 구조화해줘. actor, tension, unknown만 뽑아줘`
- `이 문제를 한 문단으로 정리하고 핵심 키워드만 추려줘`
- `compound-ideation로 이 메모 뭉치를 명확한 불렛포인트 아이디어로 발산해줘`
- `이 문제를 여러 관점으로 넓혀서 아이디어 후보를 뽑아줘`
- `이 현상을 그냥 브레인스토밍하지 말고 뭘 먼저 검증할지 좁혀줘`
- `이 메모 뭉치를 같이 생각해서 다음 실험만 추려줘`
- `이 문제를 깊게 생각해서 strongest objection과 cheapest test까지 붙여줘`
- `synth로 지금 나온 cluster, tradeoff, specificity를 압축해줘`

## Help Calls

- In conversation: `ideate help 보여줘`
- In conversation: `compound-ideation help 보여줘`
- In conversation: `ci-loop help 보여줘`
- In conversation: `loop-help 보여줘`
- In terminal: `scripts/skill-help.sh compound-ideation`
- In terminal: `scripts/skill-help.sh loop`
- To start a real working session: `scripts/start-session.sh <session-name>`
- To run the shortest deterministic pass for a session: `scripts/run-session.sh /path/to/session`
- To force a stronger explicit decision pass: `scripts/run-session.sh /path/to/session --budget low --synth-mode deep --parallel auto`
- To stop after problem framing only: `scripts/run-session.sh /path/to/session --shape structure`
- To stop after structure plus idea expansion: `scripts/run-session.sh /path/to/session --shape explore`
- Session inputs today: `00-brief.md`, `09-idea-bank.md`, `18-tradeoff-seeds.md`
- Loop outputs today: `04-parallel-plan.md`, `04-parallel-handoffs.md`, `04-parallel-notes/`, `05-axis-map.md`, `06-assumption-inversions.md`, `07-anomaly-seeds.md`, `08-lens-grid.md`, `10-clusters.md`, `15-specificity.md`, `20-tradeoffs.md`, `30-compound-packet.md`

## Low-Context Intake

When the request is too thin, ask only these:

- what phenomenon or problem are we actually working on?
- do you want structure, exploration, or a decision-ready output?
- what constraint matters most right now?

## How Agents Work Today

- `scripts/run-session.sh` is the shortest deterministic wrapper.
- `scripts/infer_session_shape.py` lets that wrapper auto-route from current session contents.
- `scripts/resolve_user_defaults.py` lets that wrapper reuse only repeated explicit preferences.
- `scripts/run-loop.sh` is the lower-level backend path.
- `scripts/plan_parallel_mode.py` decides whether bounded second passes are worth planning.
- `scripts/build_parallel_handoffs.py` turns the selected plan into compact sub-agent instructions.
- `scripts/merge_parallel_notes.py` turns note files from those selected passes into one merge view.
- `agents/` are optional role prompts, not an auto-run multi-agent engine.
- The front door only needs to promise a bounded path and a clear output shape.
- If you want real second opinions, use the selected handoffs, not improvised full-context prompts.
- Keep detailed worker ordering in the loop docs.

## When We Use `axis`

Use `axis` when:

- the problem still feels flat
- there may be multiple actors, moments, or control levels hiding in one sentence
- you want better divergence quality before clustering

Skip `axis` when:

- the user explicitly wants a very fast rough pass
- the problem is already clearly one-dimensional

## When We Use `synth`

Use `synth` when:

- you already have enough structure to compress
- you want a small number of tests to run instead of another idea list
- you need cheap tests and failure signals for decision-making
- the shortlist already exists and you want deeper critique with `synth deep`

Do not start with `synth` unless:

- the user explicitly wants a rough compression pass
- there is already a strong shortlist and only the final narrowing is missing

## Recommended Default

For most general phenomenon/problem work:

- `structure -> explore -> pressure -> decide`

For a shorter pass:

- `structure -> explore -> decide`

For a fast rough pass:

- `structure`

## Final Rule

This loop is not mainly for producing many ideas.
It is mainly for leaving the session with the right shape for the moment: structured keywords, concrete bullets, or a small number of testable bets.
The public default name for that behavior is `compound-ideation`.
