# Prompt Recipes

Use these when you want a reliable entrypoint instead of inventing phrasing every time.

## Recipe 0: One Name Only

Use when:

- you do not want to remember internal skill names
- you want the whole process by default

Say:

```text
ideate로 이 문제를 먼저 구조화해줘.
문제는 "연구 노트는 많은데 주간 의사결정으로 잘 안 이어진다"야.
actor, tension, unknown만 뽑아줘.
```

Or:

```text
compound-ideation로 이 메모 뭉치를 bullet ideas로 발산해줘.
문제는 "연구 노트는 많은데 주간 의사결정으로 잘 안 이어진다"야.
generic하지 않게 불렛포인트로만 줘.
```

## Recipe 1: Low-Context Intake

Use when:

- the user only has a fuzzy problem statement
- you need to ask the smallest useful number of questions

Say:

```text
ideate 시작 전에 이것만 확인해줘:
1. 지금 다루는 현상/문제 한 줄
2. 원하는 출력은 구조화 / 발산 / 결정 중 무엇인지
3. 가장 중요한 제약 하나
```

## Recipe 2: General Phenomenon To Hypotheses

Use when:

- you have a messy observation
- you do not want a decorative brainstorm

Say:

```text
ideate로 이 현상을 그냥 브레인스토밍하지 말고, 뭘 먼저 검증할지 좁혀줘.
문제는 "연구 노트는 많은데 주간 의사결정으로 잘 안 이어진다"야.
cheap test와 failure signal까지 포함해줘.
```

## Recipe 3: Axis-First Pressure Pass

Use when:

- the problem feels too flat
- multiple actors, moments, or control levels might be hidden

Say:

```text
axis부터 열고 tradeoff까지 먼저 가줘.
이 문제를 actor, moment, resource, control 관점으로 나누고,
어떤 모순이 핵심인지 보여줘.
```

## Recipe 4: Shortlist Compression

Use when:

- you already have clusters, tradeoffs, or specificity notes
- you need a final narrowing pass

Say:

```text
synth로 지금 나온 cluster, tradeoff, specificity를 압축해줘.
최종 결과는 top 3까지, cheap test, failure signal 2개씩으로 정리해줘.
Budget Packet도 같이 줘.
```

## Recipe 5: Deep Critique Compression

Use when:

- the shortlist looks plausible but still feels shallow
- you want one more bounded reasoning pass without exposing raw chain-of-thought

Say:

```text
synth deep로 지금 나온 cluster, tradeoff, specificity를 다시 압축해줘.
각 가설마다 mechanism, strongest objection, what would change my mind, decision trigger까지 포함해줘.
```

## Rule Of Thumb

- start with `compound-ideation` if you want the full process without thinking about internals
- `ideate` is the shortest public handle for the same thing
- start with `ci-loop` if you are still exploring and do not mind the backend name
- start with `axis` if the search space is flat
- start with `synth` if the space is already narrowed and you need decision-ready output
