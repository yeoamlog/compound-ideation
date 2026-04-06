#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TOPIC="${1:-list}"

print_list() {
  printf '%s\n' '# Compound Ideation Help'
  printf '%s\n' ''
  printf '%s\n' 'If you remember one name:'
  printf '%s\n' '- compound-ideation: public front door for the whole process'
  printf '%s\n' '- ideate: short public handle for compound-ideation'
  printf '%s\n' '- you do not need axis/tradeoff/synth unless you want fine control'
  printf '%s\n' '- pure "해줘" is too ambiguous, but a subject plus a desired shape is enough'
  printf '%s\n' ''
  printf '%s\n' 'Short handles:'
  printf '%s\n' '- compound-ideation: public front door'
  printf '%s\n' '- ideate: short public front door'
  printf '%s\n' '- ci-loop / loop: general orchestrator'
  printf '%s\n' '- axis: problem-axis-decomposer'
  printf '%s\n' '- tradeoff: triz-tradeoff-finder'
  printf '%s\n' '- synth: compound-synthesis'
  printf '%s\n' '- synth deep: compound-synthesis with bounded reasoning and critique'
  printf '%s\n' ''
  printf '%s\n' 'Auto route:'
  printf '%s\n' '- structure: keywords, actors, tensions, unknowns'
  printf '%s\n' '- explore: concrete bullet ideas'
  printf '%s\n' '- pressure: contradictions and tradeoffs'
  printf '%s\n' '- decide: a small number of bets or hypotheses'
  printf '%s\n' ''
  printf '%s\n' 'Session contract:'
  printf '%s\n' '- session inputs = 00-brief.md, 09-idea-bank.md, 18-tradeoff-seeds.md'
  printf '%s\n' '- decide runs update .compound-ideation/projects/<project>/memory.md'
  printf '%s\n' '- structure/explore stop before project memory promotion'
  printf '%s\n' '- if you want real second opinions, keep them bounded'
  printf '%s\n' ''
  printf '%s\n' 'Advanced mechanics:'
  printf '%s\n' '- scripts/run-loop.sh = deterministic loop'
  printf '%s\n' '- scripts/update_project_memory.py = survivor memory writer for decide runs'
  printf '%s\n' '- scripts/update_user_profile.py = tiny user preference tracker from explicit repeated choices'
  printf '%s\n' '- scripts/infer_session_shape.py = auto-route the session from its current contents'
  printf '%s\n' '- scripts/resolve_user_defaults.py = reuse only repeated explicit defaults'
  printf '%s\n' '- scripts/plan_parallel_mode.py = density-aware second-pass planner'
  printf '%s\n' '- scripts/build_parallel_handoffs.py = compact sub-agent handoff builder'
  printf '%s\n' '- scripts/merge_parallel_notes.py = merge view for second-pass note files'
  printf '%s\n' '- agents/*.md = optional role prompts, not auto-spawned workers'
  printf '%s\n' '- keep detailed worker ordering in the loop docs'
  printf '%s\n' ''
  printf '%s\n' 'Usage:'
  printf '%s\n' '- scripts/skill-help.sh compound-ideation'
  printf '%s\n' '- scripts/skill-help.sh ideate'
  printf '%s\n' '- scripts/skill-help.sh loop'
  printf '%s\n' '- scripts/skill-help.sh axis'
  printf '%s\n' '- scripts/skill-help.sh synth'
  printf '%s\n' '- scripts/start-session.sh my-session'
  printf '%s\n' '- scripts/start-session.sh --project my-project my-session'
  printf '%s\n' '- scripts/run-session.sh /path/to/session                          # auto-route from current contents'
  printf '%s\n' '- scripts/run-session.sh /path/to/session --budget low --synth-mode deep --parallel auto'
  printf '%s\n' '- scripts/run-session.sh /path/to/session --project my-project --budget low'
  printf '%s\n' '- scripts/run-session.sh /path/to/session --shape structure   # stop after brief framing + axis'
  printf '%s\n' '- scripts/run-session.sh /path/to/session --shape explore     # stop after idea expansion'
  printf '%s\n' '- scripts/run-loop.sh --brief <brief.md> --ideas <ideas.md> --tradeoff-seeds <tradeoffs.md> --parallel auto  # advanced'
}

print_front_door() {
  printf '%s\n' '# Compound Ideation Quick Start'
  printf '%s\n' ''
  printf '%s\n' 'Use `compound-ideation` or `ideate` when you want the whole process without naming internals.'
  printf '%s\n' ''
  printf '%s\n' 'If context is too thin, ask only these before choosing a stage:'
  printf '%s\n' '- what phenomenon/problem are we working on?'
  printf '%s\n' '- do you want structure, exploration, or a decision-ready output?'
  printf '%s\n' '- what constraint matters most right now?'
  printf '%s\n' ''
  printf '%s\n' 'Good prompts:'
  printf '%s\n' '- ideate로 이 문제를 먼저 구조화해줘. actor, tension, unknown만 뽑아줘'
  printf '%s\n' '- 이 문제를 한 문단으로 정리하고 핵심 키워드만 추려줘'
  printf '%s\n' '- compound-ideation로 이 메모 뭉치를 명확한 bullet ideas로 발산해줘'
  printf '%s\n' '- 이 문제를 여러 관점으로 넓혀서 아이디어 후보를 뽑아줘'
  printf '%s\n' '- 이 현상을 그냥 브레인스토밍하지 말고 뭘 먼저 검증할지 좁혀줘'
  printf '%s\n' '- 이 메모 뭉치를 같이 생각해서 다음 실험만 추려줘'
  printf '%s\n' ''
  printf '%s\n' 'Default path:'
  printf '%s\n' '- structure -> explore -> pressure -> decide'
  printf '%s\n' '- deterministic sessions can auto-route to the right current shape from session contents'
  printf '%s\n' ''
  printf '%s\n' 'Important:'
  printf '%s\n' '- pure "해줘" is too ambiguous without a subject'
  printf '%s\n' '- if you want more depth, ask for "deep" or "strongest objection"'
  printf '%s\n' '- if the problem is dense, use "parallel하게 봐줘" or rely on auto parallel planning'
  printf '%s\n' '- if you want real second opinions, ask for parallel passes and keep them bounded'
  printf '%s\n' '- decide runs promote only survivors into .compound-ideation/projects/<project>/memory.md'
  printf '%s\n' '- repeated explicit choices can accumulate in $CODEX_HOME/compound-ideation/profile.md'
  printf '%s\n' '- the deterministic wrapper can reuse repeated explicit defaults, but only when they are stable'
  printf '%s\n' '- if that location is not writable, the profile falls back to .compound-ideation/user-profile/profile.md'
  printf '%s\n' '- the shortest deterministic path is: scripts/run-session.sh /path/to/session'
  printf '%s\n' '- axis/tradeoff/synth are advanced handles, not required for normal use'
  printf '%s\n' '- 2 hypotheses is a good decision default, not a hard rule'
  printf '%s\n' '- for deterministic stage-only output, use --shape structure or --shape explore'
}

case "$TOPIC" in
  list|"")
    print_list
    ;;
  compound-ideation|ideate|start|basic)
    print_front_door
    ;;
  loop|ci-loop|compound-ideation-loop)
    sed -n '1,240p' \
      "$ROOT_DIR/skills/compound-ideation-loop/references/quick-trigger-guide.md"
    ;;
  axis|problem-axis-decomposer)
    sed -n '1,200p' \
      "$ROOT_DIR/skills/problem-axis-decomposer/SKILL.md"
    ;;
  synth|compound-synthesis)
    sed -n '1,200p' \
      "$ROOT_DIR/skills/compound-synthesis/SKILL.md"
    ;;
  *)
    printf 'Unknown topic: %s\n' "$TOPIC" >&2
    printf '%s\n' 'Run scripts/skill-help.sh for available topics.' >&2
    exit 1
    ;;
esac
