# Synthesis Artifact Contract

Use a compact, reference-first contract whenever token budget matters.

## Idea Records

Raw idea sources should preserve stable idea refs.

Recommended shape:

- raw idea block
  - `ID: I1`
  - `Lens: operator-reality`
  - `Idea: Turn every interview transcript into a three-bet experiment slate.`
  - `Why now: Solo founders already paste notes into LLM chats after each call.`

Clustered shape:

- `member: I1 :: Turn every interview transcript into a three-bet experiment slate.`
  - optional `lens: ...`
  - optional `why-now: ...`

## Tradeoff Records

Tradeoff outputs should preserve one contradiction per ref.

Recommended output:

- markdown table with `ID | Improve | Worsens | Why It Matters | Metric | TRIZ Direction`
- example row: `T1 | speed of synthesis | trust in interpretation | faster summaries hide the source quote | minutes from call to experiment slate | prior action, segmentation`

## Specificity Hooks

Specificity outputs should point back to the idea ref instead of duplicating the whole packet.

Recommended output:

- `S1 | idea=I1 | score=6 | signals=actor,timing,rare-terms | text=Turn every Friday interview transcript into a three-bet experiment slate for solo SaaS founders. | support=Solo founders already paste notes into LLM chats after each call.`

## Axis Map

Axis outputs can stay compact, but they should be reusable by synthesis instead of dying after divergence.

Recommended output:

- `## actor`
  - `- values: operator, manager, audience`
- `## resource`
  - `- values: time, data, trust`
- `## control`
  - `- values: manual, assisted, automated`

## Budget Packet

`compound-synthesis` should emit a shortlist packet for the final hypotheses that can be handed to a later LLM step without replaying the full artifact set.

Recommended output:

- `H1 | idea=I1 | cluster=C1 | tradeoff=T1 | specificity=S1 | failure=trust-loss/operator-load | total=21 | concept=Turn every interview transcript into a three-bet experiment slate.`

## Operating Rule

Prefer `refs + top-k shortlist + one-line rationale` over replaying full briefs, full idea banks, and full tradeoff canvases in downstream prompts.

## Final Shape

Prefer these final fields:

- `hypothesis`
- `cheap-test`
- `failure-signal-1`
- `failure-signal-2`
- `budget packet`

For `deep` mode, also prefer:

- `mechanism`
- `strongest-objection`
- `what-would-change-my-mind`
- `decision-trigger`
