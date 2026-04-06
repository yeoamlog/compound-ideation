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

## Recipe 6: Dense Problem, Bounded Parallel Passes

Use when:

- the problem has multiple actors or constraints
- you want more than one perspective without spawning every possible pass

Say:

```text
ideate로 이 문제를 봐줘.
문제가 dense하면 parallel second pass도 선택해서 구조화 -> 발산 -> 압박 -> 결정으로 가되,
모든 agent를 다 돌리진 말고 필요한 pass만 골라줘.
```

## Recipe 7: Real Parallel Second Opinions

Use when:

- you explicitly want real sub-agent critique, not just a planner artifact
- you want the safest first pair of workers

Say:

```text
이 문제를 parallel하게 봐줘.
필요한 second pass만 골라서 tradeoff-analyst부터, 그다음 synthesis-editor까지 독립 의견을 붙여줘.
전체 맥락을 다 넘기지 말고 compact handoff만 써줘.
```

## Rule Of Thumb

- start with `compound-ideation` if you want the full process without thinking about internals
- `ideate` is the shortest public handle for the same thing
- start with `ci-loop` if you are still exploring and do not mind the backend name
- start with `axis` if the search space is flat
- start with `synth` if the space is already narrowed and you need decision-ready output
