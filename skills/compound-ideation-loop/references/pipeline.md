# Pipeline Rationale

This project combines four ideas:

- `superpowers`: small composable skills, parallel agents, verification-before-completion
- `gstack`: role-focused prompts, execution discipline, complete passes instead of partial polish
- `compound engineering`: retain reusable patterns and score what is worth preserving
- `TRIZ`: mine contradictions instead of hiding them
- `multiaxis reduction`: preserve broad variation early, then reduce only on the most informative dimensions later

Preferred order:

1. `structure`: frame the phenomenon, problem, or observed pattern and extract orthogonal axes.
2. `explore`: break assumptions, harvest anomaly seeds, diverge across lenses, cluster, distill specificity, and recombine when needed.
3. `pressure`: surface contradictions, tradeoffs, and multiaxis pressure.
4. `decide`: synthesize into a small number of testable outputs, not a decorative list of ideas.

Core shape:

- `structure -> explore -> pressure -> decide`

Interpretation rule:

- stay general at the core layer
- use startup, product, or content frames only after the general loop exposes a promising direction

Do not skip directly from framing to synthesis unless the user explicitly wants a rough pass.

## Operating Rules

1. Start on the general route when the user brings a phenomenon, frustration, behavior, or observed pattern.
2. Run `axis` before heavy divergence whenever the comparison frame is still ambiguous.
3. Treat `axis` as a search-space tool, not a mandatory ritual for every tiny request.
4. Move to `tradeoff` before `synth` when the shortlist still feels too attractive and under-pressured.
5. Use `synth` only after there is enough structure to compress: clusters, tradeoffs, specificity, or a clear shortlist.
6. Pass the axis map into `synth` when it exists so decomposition pressure survives to the failure model.
7. Use `two hypotheses` as a decision-mode default, not as a global rule.
8. End with the smallest useful output shape for the user's stage, not a decorative catalog.
