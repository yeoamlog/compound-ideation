#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ACTOR_TERMS = (
    "user",
    "users",
    "customer",
    "customers",
    "founder",
    "founders",
    "team",
    "teams",
    "operator",
    "operators",
    "stakeholder",
    "stakeholders",
    "reviewer",
    "reviewers",
    "manager",
    "managers",
)

AMBIGUITY_TERMS = (
    "messy",
    "unclear",
    "ambiguous",
    "fuzzy",
    "why",
    "how",
    "phenomenon",
    "pattern",
    "note",
    "notes",
    "signal",
    "signals",
    "unknown",
)

RESEARCH_TERMS = (
    "research",
    "interview",
    "transcript",
    "notes",
    "evidence",
    "observation",
    "observed",
    "quote",
    "quotes",
)

DECISION_TERMS = (
    "prioritize",
    "priority",
    "validate",
    "validation",
    "test",
    "tests",
    "experiment",
    "experiments",
    "decision",
    "decide",
    "shortlist",
    "hypothesis",
    "hypotheses",
)

CONTRADICTION_TERMS = (
    "tradeoff",
    "trade-off",
    "contradiction",
    "contradictions",
    "tension",
    "tensions",
    "constraint",
    "constraints",
    "pressure",
    "failure",
)


def read_text(path: str | None) -> str:
    if not path:
        return ""
    return Path(path).read_text(encoding="utf-8")


def count_bullets(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.lstrip().startswith("- "))


def count_ids(text: str) -> int:
    return len(re.findall(r"\bID:\s*[A-Za-z]\d+\b", text))


def count_terms(text: str, terms: tuple[str, ...]) -> int:
    lowered = text.lower()
    return sum(lowered.count(term) for term in terms)


def unique_actor_hits(text: str) -> int:
    lowered = text.lower()
    return sum(1 for term in ACTOR_TERMS if term in lowered)


def build_metrics(brief_text: str, ideas_text: str, tradeoff_text: str) -> dict[str, int]:
    combined = "\n".join(part for part in (brief_text, ideas_text, tradeoff_text) if part)
    brief_words = len(re.findall(r"\w+", brief_text))
    idea_count = count_ids(ideas_text) or count_bullets(ideas_text)
    tradeoff_count = count_bullets(tradeoff_text)
    metrics = {
        "brief_words": brief_words,
        "brief_bullets": count_bullets(brief_text),
        "idea_count": idea_count,
        "tradeoff_count": tradeoff_count,
        "question_count": combined.count("?"),
        "actor_hits": unique_actor_hits(combined),
        "ambiguity_hits": count_terms(combined, AMBIGUITY_TERMS),
        "research_hits": count_terms(combined, RESEARCH_TERMS),
        "decision_hits": count_terms(combined, DECISION_TERMS),
        "contradiction_hits": count_terms(combined, CONTRADICTION_TERMS),
    }
    return metrics


def density_score(metrics: dict[str, int]) -> int:
    score = 0
    if metrics["brief_words"] >= 80:
        score += 1
    if metrics["brief_words"] >= 180:
        score += 1
    if metrics["idea_count"] >= 5:
        score += 1
    if metrics["idea_count"] >= 10:
        score += 1
    if metrics["tradeoff_count"] >= 2:
        score += 1
    if metrics["tradeoff_count"] >= 4:
        score += 1
    if metrics["actor_hits"] >= 3:
        score += 1
    if metrics["ambiguity_hits"] >= 4:
        score += 1
    if metrics["research_hits"] >= 3:
        score += 1
    if metrics["decision_hits"] >= 3:
        score += 1
    if metrics["contradiction_hits"] >= 3:
        score += 1
    if metrics["question_count"] >= 2:
        score += 1
    return min(score, 10)


def choose_mode(requested_mode: str, score: int) -> str:
    if requested_mode == "off":
        return "off"
    if requested_mode == "force":
        return "force"
    if score >= 8:
        return "high"
    if score >= 5:
        return "medium"
    if score >= 3:
        return "light"
    return "off"


def candidate_passes(metrics: dict[str, int], selected_mode: str) -> list[dict[str, object]]:
    candidates: list[dict[str, object]] = []

    def add(agent: str, stage: str, score: int, reason: str, input_slice: str) -> None:
        if score <= 0:
            return
        candidates.append(
            {
                "agent": agent,
                "stage": stage,
                "score": score,
                "reason": reason,
                "input_slice": input_slice,
            }
        )

    add(
        "axis-mapper",
        "structure",
        2 + (1 if metrics["actor_hits"] >= 3 else 0) + (1 if metrics["brief_words"] >= 140 else 0),
        "The problem appears to involve multiple actors or hidden comparison dimensions.",
        "brief only",
    )
    add(
        "assumption-breaker",
        "explore",
        (2 if metrics["ambiguity_hits"] >= 4 else 0) + (1 if metrics["question_count"] >= 2 else 0),
        "The request carries ambiguity or default assumptions that will anchor the search too early.",
        "brief plus the current goal and constraints",
    )
    add(
        "divergence-scout",
        "explore",
        2 + (1 if metrics["idea_count"] >= 5 else 0) + (1 if metrics["research_hits"] >= 3 else 0),
        "The note pile looks broad enough that one exploration pass will likely collapse too early.",
        "brief plus idea bank",
    )
    add(
        "anomaly-curator",
        "explore",
        (2 if metrics["research_hits"] >= 4 else 0) + (1 if metrics["idea_count"] >= 8 else 0),
        "There is enough research-like material that preserving outliers should improve divergence quality.",
        "brief, evidence, and note-heavy idea slices",
    )
    add(
        "tradeoff-analyst",
        "pressure",
        2 + metrics["tradeoff_count"] + (1 if metrics["contradiction_hits"] >= 4 else 0),
        "The request already contains enough tension that an independent contradiction pass should add signal.",
        "tradeoff seeds plus the narrowed candidate space",
    )
    add(
        "synthesis-editor",
        "decide",
        (2 if metrics["decision_hits"] >= 3 else 0) + (1 if metrics["idea_count"] >= 8 else 0) + (1 if metrics["tradeoff_count"] >= 2 else 0),
        "The output asks for narrowing or testing, so a bounded second synthesis pass can reduce overconfidence.",
        "clusters, tradeoffs, specificity, and the current shortlist",
    )

    if selected_mode == "off":
        return []

    limit_by_mode = {"light": 2, "medium": 4, "high": 6, "force": 6}
    limit = limit_by_mode[selected_mode]
    return sorted(candidates, key=lambda item: int(item["score"]), reverse=True)[:limit]


def build_plan(brief_text: str, ideas_text: str, tradeoff_text: str, requested_mode: str) -> dict[str, object]:
    metrics = build_metrics(brief_text, ideas_text, tradeoff_text)
    score = density_score(metrics)
    selected_mode = choose_mode(requested_mode, score)
    passes = candidate_passes(metrics, selected_mode)

    if selected_mode == "off":
        rationale = "The request is compact enough that the deterministic core should stay single-threaded."
    elif selected_mode == "light":
        rationale = "The problem has enough hidden structure to justify a small number of orthogonal second passes."
    elif selected_mode == "medium":
        rationale = "The request is dense enough to benefit from separate exploration and pressure passes."
    elif selected_mode == "high":
        rationale = "The request is dense and multi-constraint, so multiple bounded perspectives should run before synthesis."
    else:
        rationale = "Parallel mode was forced explicitly, so the planner emits the maximum bounded set of optional passes."

    return {
        "requested_mode": requested_mode,
        "selected_mode": selected_mode,
        "density_score": score,
        "metrics": metrics,
        "rationale": rationale,
        "passes": passes,
        "merge_rule": "Keep the deterministic core authoritative. Treat parallel passes as bounded second opinions and merge them only at clustering, tradeoff, or synthesis boundaries.",
    }


def print_markdown(plan: dict[str, object]) -> None:
    print("# Parallel Mode Plan")
    print()
    print(f"- mode-requested: {plan['requested_mode']}")
    print(f"- mode-selected: {plan['selected_mode']}")
    print(f"- density-score: {plan['density_score']}/10")
    print(f"- rationale: {plan['rationale']}")
    print()
    print("## Signals")
    for key, value in plan["metrics"].items():  # type: ignore[union-attr]
        print(f"- {key.replace('_', '-')}: {value}")

    print()
    print("## Selected Parallel Passes")
    passes = plan["passes"]  # type: ignore[assignment]
    if not passes:
        print("- none")
    else:
        for index, pass_info in enumerate(passes, start=1):
            print(f"### P{index}. {pass_info['agent']}")
            print(f"- stage: {pass_info['stage']}")
            print(f"- why: {pass_info['reason']}")
            print(f"- handoff-slice: {pass_info['input_slice']}")
            print(f"- role-weight: {pass_info['score']}")
            print()

    print("## Merge Rule")
    print(f"- {plan['merge_rule']}")
    print("- Do not run every agent by default.")
    print("- Use parallel passes only when the planner selects them or the user explicitly asks for broader second opinions.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Plan bounded parallel ideation passes based on problem density.")
    parser.add_argument("--brief", required=True)
    parser.add_argument("--ideas", default="")
    parser.add_argument("--tradeoff-seeds", default="")
    parser.add_argument("--parallel", choices=("auto", "off", "force"), default="auto")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    plan = build_plan(
        read_text(args.brief),
        read_text(args.ideas),
        read_text(args.tradeoff_seeds),
        args.parallel,
    )

    if args.json:
        print(json.dumps(plan, indent=2))
    else:
        print_markdown(plan)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
