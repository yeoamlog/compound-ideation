# Compound Packet

## Applied Techniques
- structure: brief framing, axis decomposition
- explore: clustering, specificity distillation, assumption inversion, anomaly harvesting, lens divergence
- pressure: TRIZ contradiction scan, multiaxis pressure mapping
- decide: shortlist scoring, hypothesis synthesis, bounded critique

## Decision Summary
- shortlist-size: 2 prioritized hypotheses
- recommended-next-step: Start with H1: Turn each weekly note review into a three-experiment ritual before the meeting...
- strongest-objection-first: The ritual may ask for too much prep to stay viable within 30 minutes.

## Hypotheses To Test
### Hypothesis H1
- idea-ref: I3
- tradeoff-ref: T2
- specificity-ref: S1
- concept: Turn each weekly note review into a three-experiment ritual before the meeting starts.
- hypothesis: Turn each weekly note review into a three-experiment ritual before the meeting... should help Product leads and research operators running a weekly review reduce time to next experiment without materially worsening operator load.
- scorecard: novelty=3 leverage=4 specificity=3 tradeoff-fitness=4 reusability=5 total=19
- why: Why now: Product leads need a weekly workflow that does not sprawl; Specificity: Turn each weekly note review into a three-experiment ritual before the meeting starts; Constraint fit: Must fit inside a 30 minute review ritual.
- cheap-test: Run the smallest useful version of 'Turn each weekly note review into a three-experiment ritual before...' with Product leads and research operators running a weekly review. Track minutes spent preparing the meeting and watch for regressions in operator load.
- reasoning-mode: deep
- deep-scorecard: mechanism-coherence=5 disconfirmability=5 downside-severity=5
- mechanism: Turn each weekly note review into a three-experiment ritual before the meeting... should help Product leads and research operators running a weekly review reduce minutes spent preparing the meeting within 30 minutes before operator load becomes the limiting cost.
- why-this-could-work: Why-now pressure already exists: Product leads need a weekly workflow that does not sprawl. Specificity stays anchored to Product leads need a weekly workflow that does not sprawl. It still touches the contradiction around structure of the weekly review.
- strongest-objection: The ritual may ask for too much prep to stay viable within 30 minutes.
- what-would-change-my-mind: I would demote this bet if the first thin test does not show a clear improvement in minutes spent preparing the meeting within 30 minutes, or if operator load shows up immediately.
- decision-trigger: Promote only if the first thin test shows a clear improvement in minutes spent preparing the meeting within 30 minutes without an early operator load signal.
- failure-signal: operator-load / behavior-change
- failure-signal-1: operator-load: if the workflow no longer fits the constraint 'Must fit inside a 30 minute review ritual' or adds extra manual prep, the hypothesis is too heavy to keep.
- failure-signal-2: behavior-change: if the audience does not repeat the new ritual without prompting on the second pass, adoption is too weak.

### Hypothesis H2
- idea-ref: I2
- tradeoff-ref: T1
- specificity-ref: S2
- concept: Flag the sentence most likely to trigger refusal before the team picks a next experiment.
- hypothesis: Flag the sentence most likely to trigger refusal before the team picks... should help Product leads and research operators running a weekly review reduce time to next experiment without materially worsening trust in interpretation.
- scorecard: novelty=3 leverage=3 specificity=3 tradeoff-fitness=4 reusability=5 total=18
- why: Why now: Teams only notice trust breaks during launch week; Specificity: Flag the sentence most likely to trigger refusal before the team picks a next...; Constraint fit: Must fit inside a 30 minute review ritual.
- cheap-test: Run the smallest useful version of 'Flag the sentence most likely to trigger refusal before the...' with Product leads and research operators running a weekly review. Track time to next experiment and watch for regressions in trust in interpretation.
- reasoning-mode: deep
- deep-scorecard: mechanism-coherence=5 disconfirmability=5 downside-severity=5
- mechanism: Flag the sentence most likely to trigger refusal before the team picks... should help Product leads and research operators running a weekly review reduce time to next experiment within 30 minutes before trust in interpretation becomes the limiting cost.
- why-this-could-work: Why-now pressure already exists: Teams only notice trust breaks during launch week. Specificity stays anchored to Teams only notice trust breaks during launch week. It still touches the contradiction around speed of synthesis.
- strongest-objection: The team may still distrust the output unless the source quote stays visible before time to next experiment improves.
- what-would-change-my-mind: I would demote this bet if the first thin test does not show a clear improvement in time to next experiment within 30 minutes, or if trust loss shows up immediately.
- decision-trigger: Promote only if the first thin test shows a clear improvement in time to next experiment within 30 minutes without an early trust loss signal.
- failure-signal: trust-loss / false-positive-risk
- failure-signal-1: trust-loss: if people still ask for the original quote before they act, the mechanism is not yet credible.
- failure-signal-2: false-positive-risk: if it highlights dramatic cases but misses the real refusal signal, the detection layer is steering attention to the wrong thing.

## Framed Problem
- Goal: Turn user research into weekly decisions instead of a passive note archive.
- Audience: Product leads and research operators running a weekly review.
- Constraints: Must fit inside a 30 minute review ritual.
- Anti-Goals: Do not produce a decorative summary nobody acts on.
- Tradeoffs To Watch: More structure can slow capture.
- Evaluation Axes: Time to next experiment.

## Strong Clusters
- C1 [quote / without / meetings]: Keep the original quote visible beside every recommendation in the review packet.
- C2 [launch / failure-first / teams]: Flag the sentence most likely to trigger refusal before the team picks a next experiment.
- C3 [three-experiment / starts / need]: Turn each weekly note review into a three-experiment ritual before the meeting starts.

## Idiosyncratic Hooks
- S1 | idea=I3 | score=4 | signals=timing,rare-terms | text=Turn each weekly note review into a three-experiment ritual before the meeting starts. | support=Product leads need a weekly workflow that does not sprawl.
- S2 | idea=I2 | score=4 | signals=timing,rare-terms | text=Flag the sentence most likely to trigger refusal before the team picks a next experiment. | support=Teams only notice trust breaks during launch week.

## Tradeoffs And Contradictions
- T1 | speed of synthesis | trust in interpretation | faster summaries hide the source quote | time to next experiment
- T2 | structure of the weekly review | operator load | extra prep steps make the ritual feel heavy | minutes spent preparing the meeting
- T3 | earlier refusal detection | false alarms | dramatic warnings can distract the team | share of correct refusal flags

## Cheapest Tests
- Run the smallest useful version of 'Turn each weekly note review into a three-experiment ritual before...' with Product leads and research operators running a weekly review. Track minutes spent preparing the meeting and watch for regressions in operator load.
- Run the smallest useful version of 'Flag the sentence most likely to trigger refusal before the...' with Product leads and research operators running a weekly review. Track time to next experiment and watch for regressions in trust in interpretation.
- Record which contradiction breaks first before adding scope.

## Failure Signals
- H1 primary (operator-load): operator-load: if the workflow no longer fits the constraint 'Must fit inside a 30 minute review ritual' or adds extra manual prep, the hypothesis is too heavy to keep.
- H1 secondary (behavior-change): behavior-change: if the audience does not repeat the new ritual without prompting on the second pass, adoption is too weak.
- H2 primary (trust-loss): trust-loss: if people still ask for the original quote before they act, the mechanism is not yet credible.
- H2 secondary (false-positive-risk): false-positive-risk: if it highlights dramatic cases but misses the real refusal signal, the detection layer is steering attention to the wrong thing.

## Deep Critique Summary
- H1: objection=The ritual may ask for too much prep to stay viable within 30 minutes. | trigger=Promote only if the first thin test shows a clear improvement in minutes spent...
- H2: objection=The team may still distrust the output unless the source quote stays visible before time to... | trigger=Promote only if the first thin test shows a clear improvement in time to...

## Open Questions
- What evidence would falsify 'Turn each weekly note review into a three-experiment ritual before...' before build?
- Which user segment feels 'structure of the weekly review' versus 'operator load' most sharply?
- Which manual fallback still respects the constraint 'Must fit inside a 30 minute review ritual.'?

## Budget Packet
- H1 | idea=I3 | cluster=C3 | tradeoff=T2 | specificity=S1 | failure=operator-load/behavior-change | total=19 | concept=Turn each weekly note review into...
- H2 | idea=I2 | cluster=C2 | tradeoff=T1 | specificity=S2 | failure=trust-loss/false-positive-risk | total=18 | concept=Flag the sentence most likely to...

