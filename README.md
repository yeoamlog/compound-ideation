# Compound Ideation

`compound-ideation` is a Codex-native skill bundle for turning a messy phenomenon, problem, or note pile into the right next shape: a structured frame, concrete bullet ideas, or a small shortlist when you are ready to narrow.

License: [MIT](LICENSE)

## What It Does

It can move work through:

- structure
- exploration
- pressure
- decision

## Fast Mental Model

- if you remember one name, use `compound-ideation`
- if you want the shortest version, use `ideate`
- use `compound-ideation` when you want the whole process from messy problem to structure, ideas, or a shortlist
- use `synth` when you already have clusters, tradeoffs, or a shortlist and want compression
- use `axis` only when you want stage-level control and the problem still feels flat

## Install In Codex

From this repo root:

```bash
bash scripts/install_to_codex.sh
```

Then restart your Codex session so skill discovery refreshes.

After restart, you can call it with:

- `$compound-ideation`
- or natural prompts like `ideate로 이 문제를 먼저 구조화해줘.`

If you want to remove the links later:

```bash
bash scripts/uninstall_from_codex.sh
```

## Advanced Mechanics

- `ci-loop` is the backend orchestrator underneath `scripts/run-session.sh`
- `scripts/run-loop.sh` is the real deterministic execution path today
- decide runs promote only the surviving shortlist into `.compound-ideation/projects/<project>/memory.md`
- structure and explore leave detailed session artifacts only
- `scripts/plan_parallel_mode.py` selects bounded second-pass prompts when the request is dense enough
- `scripts/build_parallel_handoffs.py` turns the selected passes into compact sub-agent instructions
- `scripts/merge_parallel_notes.py` merges second-pass note files back into one integration view
- `scripts/update_project_memory.py` rewrites the latest project memory and `state.json` for decide runs
- `scripts/update_user_profile.py` keeps a small user profile under `$CODEX_HOME` (or `~/.codex`) from repeated explicit choices
- `scripts/infer_session_shape.py` auto-routes a session to structure/explore/decide from current contents
- `scripts/resolve_user_defaults.py` reuses only repeated explicit preferences as safe defaults
- files in `agents/` are optional role prompts, not auto-run workers
- `--parallel auto` writes `04-parallel-plan.md`, `04-parallel-handoffs.md`, and `04-parallel-notes/`
- if you do spawn real workers, keep the pass bounded and follow the loop docs
- if you want a deeper critique pass, use `synth` in `deep` mode instead of assuming hidden CoT exists

## What Files Actually Matter

If you are maintaining or evaluating this plugin, keep your attention on these first:

- `README.md` = the public entry and operator-facing quick start
- `skills/compound-ideation/SKILL.md` = the public front door and auto-route contract
- `scripts/skill-help.sh` = the shortest operator help surface
- `scripts/run-session.sh` = the shortest deterministic command
- `scripts/run-loop.sh` = the real execution path underneath
- `scripts/update_project_memory.py` = private runtime memory writer for surviving decide outputs
- `scripts/update_user_profile.py` = small user preference tracker from explicit repeated choices
- `scripts/infer_session_shape.py` = session-content router for zero-friction deterministic runs
- `scripts/resolve_user_defaults.py` = safe default resolver from repeated explicit choices
- `scripts/plan_parallel_mode.py` = density-aware second-pass selector
- `scripts/build_parallel_handoffs.py` = compact handoff builder for selected parallel passes
- `scripts/merge_parallel_notes.py` = merge view for selected parallel note files
- `skills/compound-ideation-loop/SKILL.md` = the orchestration contract
- `skills/compound-synthesis/SKILL.md` = the final compression contract
- `skills/compound-ideation-loop/references/quick-trigger-guide.md` = the operator wording and trigger rules
- `skills/compound-ideation-loop/references/pipeline.md` = the rationale for the sequence
- `skills/compound-ideation-loop/references/parallel-execution.md` = the safest first real worker policy

Treat these as advanced or optional:

- `agents/*.md` = optional second-pass prompts, not auto-run workers
- most `skills/*/references/*.md` = advanced reference material, not the default surface
- `examples/showcase/` = proof-of-use and landing-page evidence
- `examples/sessions/` = legacy or private-style examples, not the core product surface

If this repo still feels too large, reduce the visible surface before adding new techniques.

## Quick Start

The intended flow is simple:

1. ask in natural language
2. run one command only if you want deterministic file output
3. open the output and start with the summary

Copyable examples come first. The visual strip is optional proof-of-use and lives lower in the README under Showcase.

If the context is thin, the front door should ask for these three things first:

- what phenomenon or problem we are actually working on
- whether you want `structure`, `explore`, or `decide`
- the one constraint that matters most

If you only want one public trigger, use this kind of prompt:

```text
ideate로 이 문제를 먼저 구조화해줘.
```

Or:

```text
compound-ideation로 이 메모 뭉치를 bullet ideas로 발산해줘.
```

Or:

```text
이 현상을 그냥 브레인스토밍하지 말고 뭘 먼저 검증할지 좁혀줘.
```

You do not need to know `axis`, `tradeoff`, or `synth` for normal use.
Pure `해줘` by itself is too ambiguous, but once you include the subject, the full process can be the default.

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

Or lock the project memory target up front:

```bash
bash scripts/start-session.sh --project my-project my-session
```

Shortest deterministic run:

```bash
bash scripts/run-session.sh /path/to/my-session
```

That single command auto-routes to `structure`, `explore`, or `decide` from the current session contents.

Explicit deeper decision run:

```bash
bash scripts/run-session.sh /path/to/my-session --budget low --synth-mode deep --parallel auto
```

That `decide` run updates:

```text
.compound-ideation/projects/<project>/memory.md
```

Only survivors are promoted there. `structure` and `explore` keep their output inside the session only.

Across all runs, a very small user profile can also accumulate under:

```text
$CODEX_HOME/compound-ideation/profile.md
```

or `~/.codex/compound-ideation/profile.md` when `CODEX_HOME` is not set.
If that location is not writable, the profile falls back to:

```text
.compound-ideation/user-profile/profile.md
```

It learns only from repeated explicit choices like `--budget low`, `--synth-mode deep`, or `--parallel auto`.
If a preference is not repeated enough, it is ignored instead of silently becoming a default.

Stage-only deterministic runs:

```bash
bash scripts/run-session.sh /path/to/my-session --shape structure
bash scripts/run-session.sh /path/to/my-session --shape explore
```

Bundle audit:

```bash
python3 scripts/redteam_skill_bundle.py
```

Surface audit:

```bash
python3 scripts/audit_surface.py
```

Parallel planning audit:

```bash
python3 scripts/plan_parallel_mode.py --brief /path/to/00-brief.md --ideas /path/to/09-idea-bank.md --tradeoff-seeds /path/to/18-tradeoff-seeds.md --parallel auto
```

Parallel merge view:

```bash
python3 scripts/merge_parallel_notes.py --notes-dir /path/to/my-session/04-parallel-notes
```

Public-safe standalone export:

```bash
bash scripts/export-public-repo.sh /tmp/compound-ideation
```

## Three-Step Start

1. Natural-language entry

```text
ideate로 이 문제를 먼저 구조화해줘.
```

2. Deterministic run

```bash
bash scripts/run-session.sh /path/to/my-session
```

If you want a stronger explicit decision pass:

```bash
bash scripts/run-session.sh /path/to/my-session --budget low --synth-mode deep --parallel auto
```

If you only want the earlier shape:

```bash
bash scripts/run-session.sh /path/to/my-session --shape structure
bash scripts/run-session.sh /path/to/my-session --shape explore
```

3. Read the packet

```bash
sed -n '1,120p' /path/to/my-session/30-compound-packet.md
```

Advanced:

```bash
bash scripts/run-loop.sh --brief ... --ideas ... --tradeoff-seeds ... --out-dir ...
```

## What To Say

- `ideate로 이 문제를 먼저 구조화해줘. actor, tension, unknown만 뽑아줘`
- `이 문제를 한 문단으로 정리하고 핵심 키워드만 추려줘`
- `compound-ideation로 이 메모 뭉치를 bullet ideas로 발산해줘`
- `이 문제를 여러 관점으로 넓혀서 아이디어 후보를 뽑아줘`
- `이 현상을 그냥 브레인스토밍하지 말고 뭘 먼저 검증할지 좁혀줘`
- `이 메모 뭉치를 같이 생각해서 다음 실험만 추려줘`
- `이 문제를 깊게 생각해서 strongest objection과 cheapest test까지 붙여줘`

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
- a private project memory that keeps only the latest surviving bets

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
