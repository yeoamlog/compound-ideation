# CI Loop Terminal Transcript

This is a compact terminal transcript for the weekly-review showcase.

## 1. Ask For Help

```bash
$ bash plugins/compound-ideation/scripts/skill-help.sh loop
```

```text
# Quick Trigger Guide

- `ci-loop` = the general orchestrator
- `axis` = split the problem into comparison dimensions
- `tradeoff` = surface contradictions
- `synth` = compress the work into a small shortlist, cheap tests, and failure signals

- `ideate로 이 현상을 먼저 구조화해줘`
- `axis부터 열고 divergence 한 다음 tradeoff랑 synth까지 가줘`
```

## 2. Run The Deterministic Loop

```bash
$ bash plugins/compound-ideation/scripts/run-loop.sh \
    --brief plugins/compound-ideation/examples/showcase/weekly-review/brief.md \
    --ideas plugins/compound-ideation/examples/showcase/weekly-review/ideas.md \
    --tradeoff-seeds plugins/compound-ideation/examples/showcase/weekly-review/raw-tradeoffs.md \
    --out-dir plugins/compound-ideation/examples/showcase/weekly-review \
    --budget low
```

```text
# Loop Run Complete
- output-dir: plugins/compound-ideation/examples/showcase/weekly-review
- stages: structure -> explore -> pressure -> decide
- axis-map: plugins/compound-ideation/examples/showcase/weekly-review/05-axis-map.md
- clusters: plugins/compound-ideation/examples/showcase/weekly-review/10-clusters.md
- specificity: plugins/compound-ideation/examples/showcase/weekly-review/15-specificity.md
- tradeoffs: plugins/compound-ideation/examples/showcase/weekly-review/20-tradeoffs.md
- packet: plugins/compound-ideation/examples/showcase/weekly-review/30-compound-packet.md
```

## 3. Read The Final Packet

```bash
$ sed -n '1,220p' plugins/compound-ideation/examples/showcase/weekly-review/30-compound-packet.md
```

```text
## Decision Summary
- recommended-next-step: Start with H1 ...

## Hypotheses To Test

### Hypothesis H1
- concept: Turn each weekly note review into a three-experiment ritual before the meeting starts.
- cheap-test: Run the smallest useful version ...
- failure-signal-1: operator-load ...

### Hypothesis H2
- concept: Flag the sentence most likely to trigger refusal before the team picks a next experiment.
- cheap-test: Run the smallest useful version ...
- failure-signal-1: trust-loss ...
```

## Why This Matters

The terminal path shows the intended operator experience:

1. get a quick reminder of the handles
2. run one command
3. open a packet with a small decision-ready shortlist
