# Compound Ideation

`compound-ideation` is a Codex-native skill bundle for turning a messy phenomenon, problem, or note pile into the right next shape: structured keywords, concrete bullet ideas, or a small decision-ready shortlist.

![CI Loop proof of use](examples/showcase/weekly-review/run-loop-strip.svg)

License: [MIT](LICENSE)

## What It Does

Instead of stopping at brainstorming, it pushes work through:

- structure
- exploration
- pressure
- decision

## Fast Mental Model

- if you remember one name, use `compound-ideation`
- if you want the shortest version, use `ideate`
- use `compound-ideation` when you want the whole process from messy problem to a useful next output
- use `synth` when you already have clusters, tradeoffs, or a shortlist and want compression
- use `axis` only when you want stage-level control and the problem still feels flat

## Agent Reality

- `scripts/run-loop.sh` is the real deterministic execution path today
- files in `agents/` are optional role prompts for extra manual or parallel passes
- `ci-loop` does not auto-spawn those agents by itself right now
- if you do nothing special, the loop still works through the scripts under `skills/*/scripts`
- if you want a deeper critique pass, use `synth` in `deep` mode instead of assuming hidden CoT exists

## Quick Start

If you only want one public trigger, use this kind of prompt:

```text
ideate로 이 문제를 먼저 구조화해줘.
```

Or:

```text
compound-ideation로 이 메모 뭉치를 bullet ideas로 발산해줘.
```

You do not need to know `axis`, `tradeoff`, or `synth` for normal use.
Pure `해줘` by itself is too ambiguous, but once you include the subject, the full process can be the default.
If the context is thin, the front door should ask for:

- what phenomenon or problem we are actually working on
- whether you want `structure`, `explore`, or `decide`
- the one constraint that matters most

Help:

```bash
bash scripts/skill-help.sh compound-ideation
```

Advanced help:

```bash
bash scripts/skill-help.sh loop
```

Start a fresh session scaffold:

```bash
bash scripts/start-session.sh my-session
```

One-command deterministic pass:

```bash
bash scripts/run-loop.sh \
  --brief /path/to/00-brief.md \
  --ideas /path/to/09-idea-bank.md \
  --tradeoff-seeds /path/to/18-tradeoff-seeds.md \
  --out-dir /path/to/out \
  --synth-mode deep \
  --budget low
```

Bundle audit:

```bash
python3 scripts/redteam_skill_bundle.py
```

Public-safe standalone export:

```bash
bash scripts/export-public-repo.sh /tmp/compound-ideation
```

## What To Say

- `ideate로 이 문제를 검증 shortlist와 cheap test까지 정리해줘`
- `compound-ideation로 이 메모 뭉치를 bullet ideas로 발산해줘`
- `이 현상을 그냥 브레인스토밍하지 말고 뭘 먼저 검증할지 좁혀줘`
- `이 메모 뭉치를 같이 생각해서 다음 실험 2개까지 뽑아줘`
- `ci-loop로 이 현상을 검증 shortlist까지 밀어줘`
- `axis부터 열고 tradeoff랑 synth까지 가줘`
- `synth로 지금 나온 cluster, tradeoff, specificity를 압축해줘`
- `synth deep로 strongest objection까지 포함해서 다시 압축해줘`

## Before And After

Before:
- raw idea list with 5-15 bullets
- tensions are implicit
- nobody knows which test to run first

After:
- structured problem frame
- concrete bullet ideas
- a small shortlist with cheap tests
- primary and secondary failure signals
- a compact budget packet for downstream handoff

## Showcase

Generated example:

- inputs: [`brief.md`](examples/showcase/weekly-review/brief.md)
- inputs: [`ideas.md`](examples/showcase/weekly-review/ideas.md)
- inputs: [`raw-tradeoffs.md`](examples/showcase/weekly-review/raw-tradeoffs.md)
- output: [`30-compound-packet.md`](examples/showcase/weekly-review/30-compound-packet.md)

Proof of use:

- visual strip: [`run-loop-strip.svg`](examples/showcase/weekly-review/run-loop-strip.svg)
- terminal transcript: [`terminal-transcript.md`](examples/showcase/weekly-review/terminal-transcript.md)
- before/after snapshot: [`before-after.md`](examples/showcase/weekly-review/before-after.md)
- asciinema-style cast: [`run-loop.cast`](examples/showcase/weekly-review/run-loop.cast)
- prompt recipes: [`prompt-recipes.md`](examples/prompt-recipes.md)

Supporting references:

- trigger guide: [`quick-trigger-guide.md`](skills/compound-ideation-loop/references/quick-trigger-guide.md)
- demo scenarios: [`demo-scenarios.md`](skills/compound-ideation-loop/references/demo-scenarios.md)
- loop rationale: [`pipeline.md`](skills/compound-ideation-loop/references/pipeline.md)
- public release checklist: [`PUBLIC_RELEASE_CHECKLIST.md`](PUBLIC_RELEASE_CHECKLIST.md)
