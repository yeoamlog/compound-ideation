#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT_DIR / "scripts"))

from ideation_guardrails import (
    ensure_substantive_lines,
    is_placeholder_text,
    looks_like_ref,
    parse_idea_records,
    strip_bullet,
    substantive_section_lines,
)

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "how",
    "if",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "with",
}

ACTION_WORDS = {
    "build",
    "capture",
    "convert",
    "flag",
    "frame",
    "generate",
    "keep",
    "make",
    "preserve",
    "route",
    "score",
    "show",
    "surface",
    "test",
    "turn",
}

MECHANISM_WORDS = {
    "dashboard",
    "experiment",
    "grid",
    "loop",
    "packet",
    "quote",
    "report",
    "ritual",
    "slate",
    "summary",
    "system",
    "workflow",
}

NOVELTY_LENSES = {
    "anomaly",
    "counter-position",
    "failure-first",
    "operator-reality",
    "odd signal",
}

SECTION_ORDER = (
    ("Goal", "goal"),
    ("Audience", "audience"),
    ("Constraints", "constraints"),
    ("Anti-Goals", "anti-goals"),
    ("Tradeoffs To Watch", "tradeoffs to watch"),
    ("Evaluation Axes", "evaluation axes"),
    ("Evidence", "evidence"),
)

FLOW_STAGE_ORDER = ("structure", "explore", "pressure", "decide")

BUDGET_LIMITS = {
    "low": {"framed": 6, "clusters": 3, "hooks": 2, "bets": 2},
    "medium": {"framed": 10, "clusters": 4, "hooks": 4, "bets": 3},
    "high": {"framed": 14, "clusters": 6, "hooks": 6, "bets": 5},
}

TRUST_WORDS = {
    "accuracy",
    "confidence",
    "defensible",
    "interpretation",
    "quote",
    "quotes",
    "source",
    "trust",
    "visible",
}

WORKFLOW_WORDS = {
    "capture",
    "manual",
    "meeting",
    "minutes",
    "operator",
    "prep",
    "process",
    "review",
    "ritual",
    "slate",
    "steps",
    "weekly",
    "workflow",
}

ADOPTION_WORDS = {
    "adoption",
    "behavior",
    "founders",
    "habit",
    "operators",
    "review",
    "team",
    "teams",
    "users",
    "weekly",
    "workflow",
}

TIME_WORDS = {
    "after",
    "before",
    "daily",
    "during",
    "friday",
    "launch",
    "thursday",
    "timing",
    "today",
}

DATA_WORDS = {
    "chat",
    "data",
    "evidence",
    "interview",
    "markdown",
    "note",
    "notes",
    "quote",
    "quotes",
    "research",
    "signal",
    "signals",
    "source",
    "transcript",
    "transcripts",
}

REVERSIBILITY_WORDS = {
    "automate",
    "automatic",
    "decision",
    "default",
    "generate",
    "replace",
    "route",
    "system",
    "workflow",
}

DETECTION_WORDS = {
    "anomaly",
    "detect",
    "detection",
    "flag",
    "flags",
    "predict",
    "refusal",
    "risk",
    "score",
    "signal",
}

GENERIC_METRIC_WORDS = {
    "confidence",
    "decision",
    "ideas",
    "insight",
    "novelty",
    "quality",
    "trust",
}


@dataclass(frozen=True)
class FailureDimension:
    key: str
    label: str
    observability_bonus: float


@dataclass(frozen=True)
class AxisEntry:
    name: str
    values: tuple[str, ...]
    why: str = ""


@dataclass(frozen=True)
class DeepReview:
    mechanism: str
    why_this_could_work: str
    strongest_objection: str
    what_would_change_my_mind: str
    decision_trigger: str
    mechanism_coherence: int
    disconfirmability: int
    downside_severity: int


FAILURE_DIMENSIONS = (
    FailureDimension("trust-loss", "trust-loss", 2.0),
    FailureDimension("operator-load", "operator-load", 2.0),
    FailureDimension("behavior-change", "behavior-change", 1.5),
    FailureDimension("observability-gap", "observability-gap", 2.5),
    FailureDimension("timing-fragility", "timing-fragility", 1.5),
    FailureDimension("data-dependency", "data-dependency", 1.5),
    FailureDimension("reversibility-risk", "reversibility-risk", 1.0),
    FailureDimension("false-positive-risk", "false-positive-risk", 1.5),
)

FAILURE_DIMENSION_INDEX = {
    dimension.key: dimension for dimension in FAILURE_DIMENSIONS
}


@dataclass
class Tradeoff:
    id: str
    improve: str
    worsens: str
    why: str
    metric: str

    def summary(self) -> str:
        parts = [self.improve, self.worsens, self.why]
        if self.metric:
            parts.append(self.metric)
        return " | ".join(parts)


@dataclass
class SpecificityHook:
    id: str
    idea_ref: str
    text: str
    score: int
    signals: list[str]
    support: str = ""


@dataclass
class Candidate:
    id: str
    idea: str
    lens: str = ""
    why_now: str = ""
    cluster_label: str = ""
    cluster_id: str = ""
    outlier: bool = False

    @property
    def combined_text(self) -> str:
        parts = [self.idea]
        if self.lens:
            parts.append(self.lens)
        if self.why_now:
            parts.append(self.why_now)
        if self.cluster_label:
            parts.append(self.cluster_label)
        return " ".join(part for part in parts if part)


@dataclass
class Bet:
    candidate: Candidate
    novelty: int
    leverage: int
    specificity: int
    tradeoff_fitness: int
    reusability: int
    matched_tradeoff: Tradeoff
    matched_tradeoff_overlap: float
    matched_hook: SpecificityHook | None
    goal_overlap: float
    evidence_overlap: float
    failure_vector: dict[str, int]
    failure_reasons: dict[str, list[str]]
    axis_pressure: tuple[str, ...]
    selected_failure_dims: tuple[str, ...] = ()
    deep_review: DeepReview | None = None

    @property
    def total(self) -> int:
        return (
            self.novelty
            + self.leverage
            + self.specificity
            + self.tradeoff_fitness
            + self.reusability
        )


def tokenize(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9][a-z0-9-]+", text.lower())
        if token not in STOPWORDS
    }


def overlap_score(left: str, right: str) -> float:
    left_tokens = tokenize(left)
    right_tokens = tokenize(right)
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)


def shorten(text: str, max_words: int = 16) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "..."


def clean_phrase(text: str) -> str:
    normalized = strip_bullet(text).strip()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.rstrip(" .")


def first_line(lines: list[str], fallback: str) -> str:
    return clean_phrase(lines[0]) if lines else clean_phrase(fallback)


def metric_label(tradeoff: Tradeoff, evaluation_axes: list[str]) -> str:
    return clean_phrase(tradeoff.metric or first_line(evaluation_axes, tradeoff.improve))


def readable_dimension(key: str) -> str:
    return key.replace("-", " ")


def metric_goal_phrase(metric: str) -> str:
    normalized = clean_phrase(metric)
    lower = normalized.lower()
    if lower.startswith("time to "):
        return f"reduce {lower}"
    if lower.startswith("minutes ") or lower.endswith(" minutes"):
        return f"reduce {lower}"
    if lower.startswith("share of ") or lower.endswith(" rate"):
        return f"increase {lower}"
    return f"improve {lower}"


def metric_evidence_phrase(metric: str, verb: str = "show") -> str:
    return f"{verb} a clear improvement in {clean_phrase(metric).lower()}"


def keyword_hits(*texts: str, keywords: set[str]) -> set[str]:
    hits: set[str] = set()
    for text in texts:
        hits |= tokenize(text) & keywords
    return hits


def add_failure_signal(
    scores: dict[str, int],
    reasons: dict[str, list[str]],
    key: str,
    points: int,
    reason: str,
) -> None:
    if points <= 0:
        return
    scores[key] = scores.get(key, 0) + points
    bucket = reasons.setdefault(key, [])
    if reason and reason not in bucket:
        bucket.append(reason)


def cap_scores(scores: dict[str, int], maximum: int = 5) -> dict[str, int]:
    return {key: min(value, maximum) for key, value in scores.items() if value > 0}


def extract_time_window(candidate: Candidate, constraints: list[str]) -> str:
    source = " ".join([candidate.why_now, " ".join(constraints)]).lower()
    minute_match = re.search(r"\b\d+\s*minute[s]?\b", source)
    if minute_match:
        window = re.sub(r"\s+", " ", minute_match.group(0))
        if window.endswith(" minute"):
            return window + "s"
        return window
    for phrase in (
        "launch week",
        "after each call",
        "weekly review",
        "weekly",
        "friday",
        "today",
    ):
        if phrase in source:
            return phrase
    if tokenize(source) & {"week", "weekly"}:
        return "one weekly cycle"
    return "one review cycle"


def time_window_phrase(candidate: Candidate, constraints: list[str]) -> str:
    raw = extract_time_window(candidate, constraints)
    if re.search(r"\bminute[s]?\b", raw):
        return f"within {raw}"
    if raw == "launch week":
        return "during launch week"
    if raw == "after each call":
        return "after each call"
    if raw == "weekly review":
        return "during a weekly review"
    if raw == "weekly":
        return "within a weekly cadence"
    if raw == "friday":
        return "by Friday"
    if raw == "today":
        return "today"
    if raw == "one weekly cycle":
        return "within one weekly cycle"
    if raw == "one review cycle":
        return "within one review cycle"
    return f"during {raw}"


def parse_axis_map(path: str | None) -> dict[str, AxisEntry]:
    if not path:
        return {}

    axes: dict[str, AxisEntry] = {}
    current_name = ""
    current_why = ""
    current_values: tuple[str, ...] = ()

    def flush() -> None:
        nonlocal current_name, current_why, current_values
        if not current_name:
            return
        if current_values:
            axes[current_name] = AxisEntry(name=current_name, values=current_values, why=current_why)
        current_name = ""
        current_why = ""
        current_values = ()

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("# "):
            continue
        if stripped.startswith("## "):
            flush()
            heading = stripped[3:].strip().lower()
            if heading in {"ignored dimension prompt", "candidate axes", "underused dimensions"}:
                current_name = ""
                continue
            current_name = heading
            continue
        if not current_name and stripped.startswith("- axis:"):
            value = stripped.split(":", 1)[1].strip().lower()
            if value and not is_placeholder_text(value):
                current_name = value
            continue
        if stripped.startswith("- why:") and current_name:
            current_why = stripped.split(":", 1)[1].strip()
            continue
        if stripped.startswith("- values:") and current_name:
            values = [
                value.strip().lower()
                for value in stripped.split(":", 1)[1].split(",")
                if value.strip() and not is_placeholder_text(value.strip())
            ]
            current_values = tuple(values)

    flush()

    if path and not axes:
        ensure_substantive_lines(path, "axis map lines", min_count=1)
        raise SystemExit(
            f"No substantive axis values found in {path}. "
            "Run problem-axis-decomposer on a real brief before synthesis."
        )

    return axes


def parse_tradeoffs(path: str) -> list[Tradeoff]:
    tradeoffs: list[Tradeoff] = []
    next_id = 1

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if len(cells) < 4:
                continue
            if cells[0].lower() == "id" or cells[0].lower() == "improve" or set("".join(cells)) == {"-"}:
                continue
            if looks_like_ref(cells[0]):
                tradeoff_id, improve, worsens, why = cells[:4]
                metric = cells[4] if len(cells) > 4 else ""
            else:
                tradeoff_id = f"T{next_id}"
                improve, worsens, why = cells[:3]
                metric = cells[3] if len(cells) > 3 else ""
        elif stripped.startswith("- "):
            payload = stripped[2:].strip()
            if is_placeholder_text(payload):
                continue
            cells = [cell.strip() for cell in payload.split("|")]
            if len(cells) < 3:
                continue
            if looks_like_ref(cells[0]):
                tradeoff_id = cells[0]
                cells = cells[1:]
            else:
                tradeoff_id = f"T{next_id}"
            improve, worsens, why = cells[:3]
            metric = cells[3] if len(cells) > 3 else ""
        else:
            continue

        tradeoffs.append(Tradeoff(id=tradeoff_id, improve=improve, worsens=worsens, why=why, metric=metric))
        next_id += 1

    if not tradeoffs:
        raise SystemExit(
            f"No substantive tradeoff rows found in {path}. "
            "Replace the template contradiction with a real one before synthesis."
        )
    return tradeoffs


def parse_specificity_hooks(path: str | None) -> list[SpecificityHook]:
    if not path:
        return []

    hooks: list[SpecificityHook] = []
    next_id = 1
    legacy_pattern = re.compile(r"^- score=(\d+)\s+signals=([^:]+)::\s+(.+)$")

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if not stripped.startswith("- "):
            continue
        payload = stripped[2:].strip()

        if payload.startswith("S") and "|" in payload and "idea=" in payload and "score=" in payload:
            parts = [part.strip() for part in payload.split("|")]
            hook_id = parts[0] if looks_like_ref(parts[0]) else f"S{next_id}"
            fields: dict[str, str] = {}
            for part in parts[1:]:
                if "=" in part:
                    key, value = part.split("=", 1)
                    fields[key.strip().lower()] = value.strip()
            signals = [signal.strip() for signal in fields.get("signals", "").split(",") if signal.strip()]
            score = int(fields.get("score", "0") or "0")
            hooks.append(
                SpecificityHook(
                    id=hook_id,
                    idea_ref=fields.get("idea", ""),
                    text=fields.get("text", ""),
                    score=score,
                    signals=signals,
                    support=fields.get("support", ""),
                )
            )
            next_id += 1
            continue

        match = legacy_pattern.match(stripped)
        if match:
            score = int(match.group(1))
            signals = [signal.strip() for signal in match.group(2).split(",") if signal.strip()]
            hooks.append(
                SpecificityHook(
                    id=f"S{next_id}",
                    idea_ref="",
                    text=match.group(3).strip(),
                    score=score,
                    signals=signals,
                )
            )
            next_id += 1

    return hooks


def parse_candidates(path: str) -> list[Candidate]:
    candidates = []
    for record in parse_idea_records(path):
        candidates.append(
            Candidate(
                id=str(record["id"]),
                idea=str(record["idea"]),
                lens=str(record.get("lens", "")),
                why_now=str(record.get("why_now", "")),
                cluster_label=str(record.get("cluster_label", "")),
                cluster_id=str(record.get("cluster_id", "")),
                outlier=bool(record.get("outlier", False)),
            )
        )
    return candidates


def specificity_bucket(score: int) -> int:
    if score >= 7:
        return 5
    if score >= 5:
        return 4
    if score >= 3:
        return 3
    if score >= 1:
        return 2
    return 1


def find_best_hook(candidate: Candidate, hooks: list[SpecificityHook]) -> tuple[SpecificityHook | None, float]:
    ref_matches = [hook for hook in hooks if hook.idea_ref == candidate.id]
    if ref_matches:
        best = sorted(ref_matches, key=lambda hook: hook.score, reverse=True)[0]
        return best, 1.0

    best_hook = None
    best_overlap = 0.0
    candidate_text = candidate.combined_text
    for hook in hooks:
        overlap = overlap_score(candidate_text, f"{hook.text} {hook.support}".strip())
        if overlap > best_overlap:
            best_hook = hook
            best_overlap = overlap
    if best_overlap < 0.12:
        return None, 0.0
    return best_hook, best_overlap


def rank_tradeoffs(candidate: Candidate, tradeoffs: list[Tradeoff]) -> list[tuple[Tradeoff, float]]:
    ranked = [
        (tradeoff, overlap_score(candidate.combined_text, tradeoff.summary()))
        for tradeoff in tradeoffs
    ]
    return sorted(ranked, key=lambda item: item[1], reverse=True)


def choose_tradeoff(candidate: Candidate, tradeoffs: list[Tradeoff]) -> tuple[Tradeoff, float]:
    tradeoff, overlap = rank_tradeoffs(candidate, tradeoffs)[0]
    return tradeoff, max(overlap, 0.0)


def leverage_score(candidate: Candidate, goal_text: str, evidence_text: str, evaluation_text: str) -> tuple[int, float, float]:
    candidate_tokens = tokenize(candidate.idea)
    actionable = bool(candidate_tokens & ACTION_WORDS)
    goal_overlap = overlap_score(candidate.combined_text, f"{goal_text} {evaluation_text}")
    evidence_overlap = overlap_score(candidate.combined_text, evidence_text)

    score = 1
    if actionable:
        score += 1
    if candidate.why_now:
        score += 1
    if goal_overlap >= 0.08:
        score += 1
    if evidence_overlap >= 0.08:
        score += 1
    return min(score, 5), goal_overlap, evidence_overlap


def reusability_score(candidate: Candidate, hook: SpecificityHook | None) -> int:
    score = 1
    candidate_tokens = tokenize(candidate.combined_text)
    if candidate.lens or candidate.cluster_id or candidate.cluster_label:
        score += 1
    if candidate_tokens & MECHANISM_WORDS:
        score += 1
    if len(candidate.idea.split()) >= 8:
        score += 1
    if hook:
        score += 1
    return min(score, 5)


def novelty_score(candidate: Candidate, hook: SpecificityHook | None) -> int:
    score = 1
    if candidate.outlier:
        score += 2
    if candidate.lens.lower() in NOVELTY_LENSES:
        score += 1
    if hook and ("rare-terms" in hook.signals or hook.score >= 5):
        score += 1
    return min(score, 5)


def tradeoff_fitness_score(overlap: float, hook: SpecificityHook | None, candidate: Candidate) -> int:
    score = 2
    if overlap >= 0.08:
        score += 1
    if overlap >= 0.18:
        score += 1
    if hook or candidate.why_now:
        score += 1
    return min(score, 5)


def build_failure_vector(
    candidate: Candidate,
    hook: SpecificityHook | None,
    tradeoffs: list[Tradeoff],
    matched_tradeoff: Tradeoff,
    matched_tradeoff_overlap: float,
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
    evidence: list[str],
    axis_map: dict[str, AxisEntry],
) -> tuple[dict[str, int], dict[str, list[str]], tuple[str, ...]]:
    scores: dict[str, int] = {dimension.key: 0 for dimension in FAILURE_DIMENSIONS}
    reasons: dict[str, list[str]] = {}
    axis_pressure: list[str] = []

    hook_text = ""
    if hook:
        hook_text = " ".join(part for part in (hook.text, hook.support) if part)

    ranked_tradeoffs = rank_tradeoffs(candidate, tradeoffs)[:2]
    related_tradeoff_text = " ".join(tradeoff.summary() for tradeoff, _ in ranked_tradeoffs)
    audience_text = " ".join(audience)
    constraint_text = " ".join(constraints)
    evaluation_text = " ".join(evaluation_axes)
    evidence_text = " ".join(evidence)
    metric = metric_label(matched_tradeoff, evaluation_axes)
    context_text = " ".join(
        part
        for part in (
            candidate.combined_text,
            hook_text,
            matched_tradeoff.summary(),
            audience_text,
            constraint_text,
            evidence_text,
        )
        if part
    )

    def axis_hits(entry: AxisEntry) -> set[str]:
        hits = set()
        context_tokens = tokenize(context_text)
        for value in entry.values:
            value_tokens = tokenize(value)
            if value_tokens and value_tokens <= context_tokens:
                hits.add(value)
            elif value in context_text.lower():
                hits.add(value)
        return hits

    for axis_name, entry in axis_map.items():
        hits = axis_hits(entry)
        active = bool(hits)

        def mark_axis(key: str, base_points: int, matched_points: int, reason: str) -> None:
            points = matched_points if active else base_points
            if points <= 0:
                return
            add_failure_signal(scores, reasons, key, points, reason)
            if axis_name not in axis_pressure:
                axis_pressure.append(axis_name)

        if axis_name == "actor":
            mark_axis(
                "behavior-change",
                1,
                2,
                f"Axis pressure from actor values: {', '.join(hits or entry.values[:2])}.",
            )
        elif axis_name == "moment":
            mark_axis(
                "timing-fragility",
                1,
                2,
                f"Axis pressure from moment values: {', '.join(hits or entry.values[:2])}.",
            )
        elif axis_name == "resource":
            resource_values = hits or set(entry.values)
            if resource_values & {"time", "budget", "attention"}:
                mark_axis(
                    "operator-load",
                    1,
                    2,
                    f"Axis pressure from resource values: {', '.join(sorted(resource_values & {'time', 'budget', 'attention'}))}.",
                )
            if resource_values & {"data"}:
                mark_axis("data-dependency", 1, 2, "Axis pressure keeps data quality in play.")
            if resource_values & {"trust"}:
                mark_axis("trust-loss", 1, 2, "Axis pressure keeps trust as a first-class resource.")
        elif axis_name == "confidence":
            mark_axis(
                "observability-gap",
                1,
                2,
                f"Axis pressure from confidence values: {', '.join(hits or entry.values[:2])}.",
            )
            if (hits or set(entry.values)) & {"low-signal", "mixed-signal"}:
                mark_axis("false-positive-risk", 1, 2, "Low-signal confidence states increase false-positive risk.")
        elif axis_name == "surface":
            surface_values = hits or set(entry.values)
            if surface_values & {"ritual", "report", "dashboard"}:
                mark_axis("operator-load", 0, 1, "Surface axis implies an operational artifact to maintain.")
            if surface_values & {"note", "chat"}:
                mark_axis("data-dependency", 0, 1, "Surface axis depends on messy source material.")
        elif axis_name == "social-layer":
            mark_axis(
                "behavior-change",
                1,
                2,
                f"Axis pressure from social-layer values: {', '.join(hits or entry.values[:2])}.",
            )
            if (hits or set(entry.values)) & {"team", "public"}:
                mark_axis("trust-loss", 0, 1, "Social-layer pressure raises trust sensitivity.")
        elif axis_name == "control":
            mark_axis(
                "reversibility-risk",
                1,
                2,
                f"Axis pressure from control values: {', '.join(hits or entry.values[:3])}.",
            )
            if (hits or set(entry.values)) & {"automated", "autonomous"}:
                mark_axis("false-positive-risk", 1, 2, "Higher automation raises the cost of false positives.")

    trust_hits = keyword_hits(
        candidate.combined_text,
        hook_text,
        matched_tradeoff.worsens,
        matched_tradeoff.why,
        keywords=TRUST_WORDS,
    )
    if keyword_hits(matched_tradeoff.worsens, matched_tradeoff.why, keywords=TRUST_WORDS):
        add_failure_signal(
            scores,
            reasons,
            "trust-loss",
            2,
            f"Tradeoff already worsens {matched_tradeoff.worsens}.",
        )
    if {"quote", "quotes", "source", "visible"} & trust_hits:
        add_failure_signal(
            scores,
            reasons,
            "trust-loss",
            2,
            "The mechanism only feels credible when source material stays visible.",
        )
    elif trust_hits:
        add_failure_signal(
            scores,
            reasons,
            "trust-loss",
            1,
            f"Trust-sensitive terms recur here: {', '.join(sorted(trust_hits)[:3])}.",
        )

    workflow_hits = keyword_hits(
        candidate.combined_text,
        constraint_text,
        matched_tradeoff.summary(),
        keywords=WORKFLOW_WORDS,
    )
    if {"workflow", "ritual", "review", "manual", "meeting"} & workflow_hits:
        add_failure_signal(
            scores,
            reasons,
            "operator-load",
            2,
            "The hypothesis depends on a repeated workflow rather than a one-off output.",
        )
    if {"minute", "minutes", "weekly"} & tokenize(constraint_text):
        add_failure_signal(
            scores,
            reasons,
            "operator-load",
            1,
            f"Constraint leaves little room for extra steps: {shorten(first_line(constraints, constraint_text), 10)}.",
        )
    if {"minute", "minutes", "time", "speed"} & tokenize(f"{matched_tradeoff.metric} {matched_tradeoff.improve}"):
        add_failure_signal(
            scores,
            reasons,
            "operator-load",
            1,
            f"Success is still judged against a time budget: {metric}.",
        )

    adoption_hits = keyword_hits(
        candidate.combined_text,
        audience_text,
        matched_tradeoff.summary(),
        keywords=ADOPTION_WORDS,
    )
    if adoption_hits:
        add_failure_signal(
            scores,
            reasons,
            "behavior-change",
            2,
            "Someone has to repeat a new ritual before the idea compounds.",
        )
    if "adoption" in tokenize(metric) or "adoption" in tokenize(matched_tradeoff.summary()):
        add_failure_signal(
            scores,
            reasons,
            "behavior-change",
            1,
            f"The success metric already depends on changed behavior: {metric}.",
        )
    if audience and keyword_hits(audience_text, keywords={"founders", "operators", "team", "teams", "users"}):
        add_failure_signal(
            scores,
            reasons,
            "behavior-change",
            1,
            f"The audience itself must change behavior: {first_line(audience, audience_text)}.",
        )

    if not matched_tradeoff.metric:
        add_failure_signal(
            scores,
            reasons,
            "observability-gap",
            2,
            "The tradeoff row has no direct metric yet.",
        )
    elif tokenize(metric) & GENERIC_METRIC_WORDS and len(tokenize(metric)) <= 4:
        add_failure_signal(
            scores,
            reasons,
            "observability-gap",
            1,
            f"The metric is still broad rather than directly observable: {metric}.",
        )
    if not hook:
        add_failure_signal(
            scores,
            reasons,
            "observability-gap",
            1,
            "No specificity hook pins the mechanism to a concrete signal.",
        )
    if matched_tradeoff_overlap < 0.12:
        add_failure_signal(
            scores,
            reasons,
            "observability-gap",
            1,
            "The best tradeoff match is still weak, so the contradiction may be underspecified.",
        )
    if not evaluation_axes:
        add_failure_signal(
            scores,
            reasons,
            "observability-gap",
            1,
            "There is no explicit evaluation axis to anchor the experiment.",
        )

    specific_timing_hits = keyword_hits(candidate.why_now, hook_text, keywords=TIME_WORDS)
    if hook and "timing" in hook.signals:
        add_failure_signal(
            scores,
            reasons,
            "timing-fragility",
            1,
            "The specificity hook already marks timing as a decisive factor.",
        )
    if specific_timing_hits:
        add_failure_signal(
            scores,
            reasons,
            "timing-fragility",
            1,
            f"The idea depends on a narrow window: {extract_time_window(candidate, constraints)}.",
        )

    data_hits = keyword_hits(
        candidate.combined_text,
        hook_text,
        evidence_text,
        related_tradeoff_text,
        keywords=DATA_WORDS,
    )
    if data_hits:
        add_failure_signal(
            scores,
            reasons,
            "data-dependency",
            2,
            "The mechanism depends on source notes, quotes, or transcripts staying available.",
        )
    if hook and keyword_hits(hook.support, keywords={"quote", "quotes", "source", "note", "notes", "transcript"}):
        add_failure_signal(
            scores,
            reasons,
            "data-dependency",
            1,
            "The support evidence is only persuasive while the raw source stays attached.",
        )

    reversibility_hits = keyword_hits(
        candidate.combined_text,
        matched_tradeoff.summary(),
        keywords=REVERSIBILITY_WORDS,
    )
    if reversibility_hits:
        add_failure_signal(
            scores,
            reasons,
            "reversibility-risk",
            1,
            "This changes the default workflow, not just an optional analysis layer.",
        )
    if reversibility_hits and keyword_hits(matched_tradeoff.worsens, keywords={"trust", "confidence"}):
        add_failure_signal(
            scores,
            reasons,
            "reversibility-risk",
            1,
            "If it misfires, confidence drops before the team can easily roll it back.",
        )

    detection_hits = keyword_hits(
        candidate.combined_text,
        hook_text,
        matched_tradeoff.summary(),
        keywords=DETECTION_WORDS,
    )
    if detection_hits:
        add_failure_signal(
            scores,
            reasons,
            "false-positive-risk",
            2,
            "This idea asks the system to detect or flag a pattern under uncertainty.",
        )
    if candidate.lens.lower() == "failure-first":
        add_failure_signal(
            scores,
            reasons,
            "false-positive-risk",
            1,
            "Failure-first framing can overfit to the most dramatic edge case.",
        )

    return cap_scores(scores), reasons, tuple(axis_pressure)


def build_bet(
    candidate: Candidate,
    hooks: list[SpecificityHook],
    tradeoffs: list[Tradeoff],
    goal_text: str,
    evidence_text: str,
    evaluation_text: str,
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
    evidence: list[str],
    axis_map: dict[str, AxisEntry],
) -> Bet:
    hook, _ = find_best_hook(candidate, hooks)
    tradeoff, tradeoff_overlap = choose_tradeoff(candidate, tradeoffs)
    novelty = novelty_score(candidate, hook)
    leverage, goal_overlap, evidence_overlap = leverage_score(candidate, goal_text, evidence_text, evaluation_text)
    specificity = specificity_bucket(hook.score) if hook else 1
    tradeoff_fitness = tradeoff_fitness_score(tradeoff_overlap, hook, candidate)
    reusability = reusability_score(candidate, hook)
    failure_vector, failure_reasons, axis_pressure = build_failure_vector(
        candidate,
        hook,
        tradeoffs,
        tradeoff,
        tradeoff_overlap,
        audience,
        constraints,
        evaluation_axes,
        evidence,
        axis_map,
    )
    return Bet(
        candidate=candidate,
        novelty=novelty,
        leverage=leverage,
        specificity=specificity,
        tradeoff_fitness=tradeoff_fitness,
        reusability=reusability,
        matched_tradeoff=tradeoff,
        matched_tradeoff_overlap=tradeoff_overlap,
        matched_hook=hook,
        goal_overlap=goal_overlap,
        evidence_overlap=evidence_overlap,
        failure_vector=failure_vector,
        failure_reasons=failure_reasons,
        axis_pressure=axis_pressure,
    )


def primary_failure_dimension(bet: Bet) -> str:
    return bet.selected_failure_dims[0] if bet.selected_failure_dims else "observability-gap"


def trim_leading_if(text: str) -> str:
    normalized = text.strip()
    if normalized.lower().startswith("if "):
        return normalized[3:]
    return normalized


def mechanism_coherence_score(bet: Bet) -> int:
    score = 1
    if tokenize(bet.candidate.idea) & ACTION_WORDS:
        score += 1
    if tokenize(bet.candidate.combined_text) & MECHANISM_WORDS:
        score += 1
    if bet.matched_hook:
        score += 1
    if bet.matched_tradeoff_overlap >= 0.12:
        score += 1
    if bet.axis_pressure:
        score += 1
    return min(score, 5)


def disconfirmability_score(bet: Bet, constraints: list[str], evaluation_axes: list[str]) -> int:
    score = 1
    if bet.matched_tradeoff.metric:
        score += 2
    if bet.selected_failure_dims:
        score += 1
    if constraints or evaluation_axes or bet.candidate.why_now:
        score += 1
    return min(score, 5)


def downside_severity_score(bet: Bet) -> int:
    primary = primary_failure_dimension(bet)
    secondary = bet.selected_failure_dims[1] if len(bet.selected_failure_dims) > 1 else ""
    score = bet.failure_vector.get(primary, 1)
    if secondary:
        score += 1
    if bet.matched_tradeoff.worsens:
        score += 1
    return min(max(score, 1), 5)


def deep_support_points(
    bet: Bet,
    constraints: list[str],
    evidence: list[str],
    audience: list[str],
) -> list[str]:
    points: list[str] = []
    if bet.candidate.why_now:
        points.append(f"Why-now pressure already exists: {shorten(clean_phrase(bet.candidate.why_now), 16)}.")
    if bet.matched_hook:
        anchor = clean_phrase(bet.matched_hook.support or bet.matched_hook.text)
        points.append(f"Specificity stays anchored to {shorten(anchor, 14)}.")
    if bet.matched_tradeoff_overlap >= 0.18:
        points.append(
            f"It directly attacks the live contradiction around {bet.matched_tradeoff.improve}."
        )
    elif bet.matched_tradeoff_overlap >= 0.08:
        points.append(
            f"It still touches the contradiction around {bet.matched_tradeoff.improve}."
        )
    if bet.axis_pressure:
        points.append(f"It survives pressure from axes: {', '.join(bet.axis_pressure[:3])}.")
    if bet.evidence_overlap >= 0.08 and evidence:
        points.append(f"Existing evidence already points toward {shorten(first_line(evidence, ''), 14)}.")
    if audience:
        points.append(f"The audience is concrete: {shorten(first_line(audience, ''), 10)}.")
    if constraints:
        points.append(f"The test can stay bounded by {shorten(first_line(constraints, ''), 12)}.")
    return points[:3] or ["The idea creates a concrete behavior change that can be tested quickly."]


def deep_mechanism_line(bet: Bet, audience: list[str], constraints: list[str], evaluation_axes: list[str]) -> str:
    target = first_line(audience, "the target user")
    metric = metric_label(bet.matched_tradeoff, evaluation_axes)
    concept = shorten(clean_phrase(bet.candidate.idea), 12)
    return (
        f"{concept} should help {target} {metric_goal_phrase(metric)} "
        f"while keeping {clean_phrase(bet.matched_tradeoff.worsens)} from becoming the limiting cost."
    )


def deep_objection_line(
    bet: Bet,
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
) -> str:
    primary = primary_failure_dimension(bet)
    metric = metric_label(bet.matched_tradeoff, evaluation_axes)
    time_window = time_window_phrase(bet.candidate, constraints)
    if primary == "trust-loss":
        return f"The team may still distrust the output unless the source quote stays visible before {metric} improves."
    if primary == "operator-load":
        return f"The ritual may ask for too much prep to stay viable {time_window}."
    if primary == "behavior-change":
        return "People may agree with the move once but never repeat it without prompting."
    if primary == "observability-gap":
        return f"The first test may still be too fuzzy to tell whether {metric} actually changed."
    if primary == "timing-fragility":
        return f"The effect may only appear {time_window}, which makes the mechanism unreliable."
    if primary == "data-dependency":
        return "The mechanism may collapse when notes, transcripts, or source quotes are sparse."
    if primary == "reversibility-risk":
        return "The team may lock in a sticky workflow change before the move has earned trust."
    if primary == "false-positive-risk":
        return "The detector may spotlight the wrong dramatic case and steer attention away from the real refusal signal."
    signal = failure_signal_text(bet, primary, audience, constraints, evaluation_axes)
    body = trim_leading_if(signal.split(": ", 1)[1] if ": " in signal else signal)
    return body[0].upper() + body[1:] if body else signal


def deep_change_my_mind_line(
    bet: Bet,
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
) -> str:
    primary = primary_failure_dimension(bet)
    metric = metric_label(bet.matched_tradeoff, evaluation_axes)
    readable_primary = readable_dimension(primary)
    return (
        f"I would demote this bet if the first thin test does not {metric_evidence_phrase(metric)}, "
        f"or if {readable_primary} shows up immediately."
    )


def deep_decision_trigger_line(bet: Bet, constraints: list[str], evaluation_axes: list[str]) -> str:
    metric = metric_label(bet.matched_tradeoff, evaluation_axes)
    primary = primary_failure_dimension(bet)
    readable_primary = readable_dimension(primary)
    return (
        f"Promote only if the first thin test {metric_evidence_phrase(metric, 'shows')} "
        f"without an early {readable_primary} signal."
    )


def build_deep_review(
    bet: Bet,
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
    evidence: list[str],
) -> DeepReview:
    support_points = deep_support_points(bet, constraints, evidence, audience)
    return DeepReview(
        mechanism=deep_mechanism_line(bet, audience, constraints, evaluation_axes),
        why_this_could_work=" ".join(support_points),
        strongest_objection=deep_objection_line(bet, audience, constraints, evaluation_axes),
        what_would_change_my_mind=deep_change_my_mind_line(bet, audience, constraints, evaluation_axes),
        decision_trigger=deep_decision_trigger_line(bet, constraints, evaluation_axes),
        mechanism_coherence=mechanism_coherence_score(bet),
        disconfirmability=disconfirmability_score(bet, constraints, evaluation_axes),
        downside_severity=downside_severity_score(bet),
    )


def attach_deep_reviews(
    top_bets: list[Bet],
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
    evidence: list[str],
) -> None:
    for bet in top_bets:
        bet.deep_review = build_deep_review(
            bet,
            audience=audience,
            constraints=constraints,
            evaluation_axes=evaluation_axes,
            evidence=evidence,
        )


def format_brief_section(title: str, lines: list[str]) -> list[str]:
    return [f"- {title}: {strip_bullet(line)}" for line in lines if strip_bullet(line)]


def render_strong_clusters(candidates: list[Candidate], limit: int) -> list[str]:
    rendered: list[str] = []
    seen: set[tuple[str, str]] = set()
    for candidate in candidates:
        label = candidate.cluster_label or candidate.lens or ("outlier" if candidate.outlier else "candidate")
        key = (candidate.cluster_id, label)
        if key in seen:
            continue
        seen.add(key)
        ref = candidate.cluster_id or candidate.id
        rendered.append(f"- {ref} [{label}]: {shorten(candidate.idea)}")
        if len(rendered) >= limit:
            break
    return rendered


def why_line(bet: Bet, constraints: list[str], evaluation_axes: list[str]) -> str:
    reasons = []
    if bet.candidate.why_now:
        reasons.append(f"Why now: {clean_phrase(bet.candidate.why_now)}")
    if bet.matched_hook:
        reasons.append(f"Specificity: {shorten(clean_phrase(bet.matched_hook.text), 14)}")
    if constraints:
        reasons.append(f"Constraint fit: {shorten(clean_phrase(constraints[0]), 12)}")
    if evaluation_axes and bet.goal_overlap >= 0.08:
        reasons.append(f"Aligned with: {shorten(clean_phrase(evaluation_axes[0]), 10)}")
    if not reasons:
        reasons.append("It creates a concrete move instead of another abstract theme.")
    line = "; ".join(reasons[:3])
    return line if line.endswith(".") else f"{line}."


def pressure_line(bet: Bet) -> str:
    tradeoff = bet.matched_tradeoff
    line = (
        f"{tradeoff.id}: improve '{clean_phrase(tradeoff.improve)}' without breaking '{clean_phrase(tradeoff.worsens)}'. "
        f"Why it matters: {clean_phrase(tradeoff.why)}"
    )
    if tradeoff.metric:
        line += f" Metric: {clean_phrase(tradeoff.metric)}."
    return line


def hypothesis_line(bet: Bet, audience: list[str], evaluation_axes: list[str]) -> str:
    target = first_line(audience, "the target user")
    goal = clean_phrase(evaluation_axes[0]) if evaluation_axes else clean_phrase(bet.matched_tradeoff.improve)
    concept = shorten(clean_phrase(bet.candidate.idea), 12)
    return (
        f"{concept} should help {target} {metric_goal_phrase(goal)} without materially worsening "
        f"{clean_phrase(bet.matched_tradeoff.worsens)}."
    )


def experiment_line(bet: Bet, audience: list[str], evaluation_axes: list[str]) -> str:
    tradeoff = bet.matched_tradeoff
    target = first_line(audience, "the target user")
    metric = clean_phrase(tradeoff.metric or (first_line(evaluation_axes, tradeoff.improve)))
    concept = shorten(clean_phrase(bet.candidate.idea), 10)
    return (
        f"Run the smallest useful version of '{concept}' with {target}. "
        f"Track {metric} and watch for regressions in {clean_phrase(tradeoff.worsens)}."
    )


def dimension_informativeness(top_bets: list[Bet], key: str) -> float:
    scores = [bet.failure_vector.get(key, 0) for bet in top_bets]
    maximum = max(scores, default=0)
    if maximum <= 0:
        return 0.0
    contrast = maximum - min(scores)
    prevalence = sum(1 for score in scores if score > 0)
    exclusivity = 1.0 if scores.count(maximum) == 1 else 0.0
    spec = FAILURE_DIMENSION_INDEX[key]
    penalty = 0.5 if prevalence == len(scores) and contrast == 0 else 0.0
    return contrast * 1.5 + exclusivity + (maximum * 0.35) + spec.observability_bonus - penalty


def select_failure_dimensions(top_bets: list[Bet]) -> None:
    info_scores = {
        dimension.key: dimension_informativeness(top_bets, dimension.key)
        for dimension in FAILURE_DIMENSIONS
    }
    used_primary: set[str] = set()

    for bet in top_bets:
        ranked: list[tuple[float, int, str]] = []
        for dimension in FAILURE_DIMENSIONS:
            raw = bet.failure_vector.get(dimension.key, 0)
            if raw <= 0:
                continue
            score = raw * 2 + info_scores[dimension.key]
            if dimension.key in used_primary:
                score -= 0.75
            ranked.append((score, raw, dimension.key))

        if not ranked:
            bet.selected_failure_dims = ("observability-gap",)
            used_primary.add("observability-gap")
            continue

        ranked.sort(reverse=True)
        primary = ranked[0][2]
        used_primary.add(primary)

        secondary = ""
        for score, raw, key in ranked[1:]:
            if key == primary:
                continue
            if raw >= 2 or score >= ranked[0][0] - 2.5:
                secondary = key
                break

        bet.selected_failure_dims = tuple(key for key in (primary, secondary) if key)


def failure_signal_text(
    bet: Bet,
    dimension_key: str,
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
) -> str:
    metric = metric_label(bet.matched_tradeoff, evaluation_axes)
    target = first_line(audience, "the target group")
    time_window = extract_time_window(bet.candidate, constraints)
    trust_hits = keyword_hits(
        bet.candidate.combined_text,
        bet.matched_tradeoff.summary(),
        bet.matched_hook.text if bet.matched_hook else "",
        bet.matched_hook.support if bet.matched_hook else "",
        keywords={"quote", "quotes", "source", "visible"},
    )

    if dimension_key == "trust-loss":
        if trust_hits:
            return (
                "trust-loss: if people still ask for the original quote before they act, "
                "the mechanism is not yet credible."
            )
        return (
            f"trust-loss: if {clean_phrase(bet.matched_tradeoff.worsens)} gets worse as {metric} improves, "
            "the mechanism is not yet credible."
        )
    if dimension_key == "operator-load":
        constraint = shorten(first_line(constraints, "one review cycle"), 10)
        return (
            f"operator-load: if the workflow no longer fits the constraint '{constraint}' or adds extra manual prep, "
            f"the hypothesis is too heavy to keep."
        )
    if dimension_key == "behavior-change":
        return (
            "behavior-change: if the audience does not repeat the new ritual without prompting on the second pass, "
            f"adoption is too weak."
        )
    if dimension_key == "observability-gap":
        return (
            f"observability-gap: if the cheap test cannot show a clear before/after change in {metric}, "
            f"the hypothesis is still too fuzzy to trust."
        )
    if dimension_key == "timing-fragility":
        return (
            f"timing-fragility: if the effect only appears {time_window} and disappears outside that window, "
            f"the mechanism is too timing-dependent."
        )
    if dimension_key == "data-dependency":
        return (
            "data-dependency: if sparse notes, transcripts, or source quotes make the workflow collapse, "
            "the hypothesis depends on cleaner input than reality gives."
        )
    if dimension_key == "reversibility-risk":
        return (
            "reversibility-risk: if the team cannot roll back the new default quickly after a bad output, "
            "the mechanism is too sticky for this stage."
        )
    if dimension_key == "false-positive-risk":
        return (
            "false-positive-risk: if it highlights dramatic cases but misses the real refusal signal, "
            "the detection layer is steering attention to the wrong thing."
        )
    return (
        f"{dimension_key}: if {metric} does not move before the mechanism becomes clear, treat the hypothesis as weak."
    )


def open_questions(top_bets: list[Bet], constraints: list[str], evidence: list[str]) -> list[str]:
    questions = []
    if top_bets:
        lead = shorten(top_bets[0].candidate.idea, 10)
        questions.append(f"- What evidence would falsify '{lead}' before build?")
        questions.append(
            f"- Which user segment feels '{top_bets[0].matched_tradeoff.improve}' versus "
            f"'{top_bets[0].matched_tradeoff.worsens}' most sharply?"
        )
    if constraints:
        questions.append(
            f"- Which manual fallback still respects the constraint "
            f"'{shorten(strip_bullet(constraints[0]), 12)}'?"
        )
    elif evidence:
        questions.append(
            f"- Which fact in the current evidence set is still too weak to trust: "
            f"{shorten(strip_bullet(evidence[0]), 12)}?"
        )
    else:
        questions.append("- What evidence is still missing?")
    return questions[:3]


def print_section(title: str, lines: list[str]) -> None:
    print(f"## {title}")
    for line in lines:
        print(line)
    print()


def append_unique(items: list[str], value: str) -> None:
    normalized = value.strip()
    if normalized and normalized not in items:
        items.append(normalized)


def inferred_applied_techniques(
    hooks: list[SpecificityHook],
    tradeoffs: list[Tradeoff],
    axis_map: dict[str, AxisEntry],
    mode: str,
) -> dict[str, list[str]]:
    grouped = {stage: [] for stage in FLOW_STAGE_ORDER}
    append_unique(grouped["structure"], "brief framing")
    if axis_map:
        append_unique(grouped["structure"], "axis decomposition")
    append_unique(grouped["explore"], "clustering")
    if hooks:
        append_unique(grouped["explore"], "specificity distillation")
    if tradeoffs:
        append_unique(grouped["pressure"], "TRIZ contradiction scan")
    if axis_map:
        append_unique(grouped["pressure"], "multiaxis pressure mapping")
    append_unique(grouped["decide"], "shortlist scoring")
    append_unique(grouped["decide"], "hypothesis synthesis")
    if mode == "deep":
        append_unique(grouped["decide"], "bounded critique")
    return grouped


def parse_applied_techniques(entries: list[str]) -> dict[str, list[str]]:
    grouped = {stage: [] for stage in FLOW_STAGE_ORDER}
    for entry in entries:
        if "::" not in entry:
            continue
        stage, technique = entry.split("::", 1)
        stage_key = stage.strip().lower()
        if stage_key not in grouped:
            continue
        append_unique(grouped[stage_key], technique)
    return grouped


def merge_applied_techniques(*groups: dict[str, list[str]]) -> dict[str, list[str]]:
    merged = {stage: [] for stage in FLOW_STAGE_ORDER}
    for group in groups:
        for stage in FLOW_STAGE_ORDER:
            for technique in group.get(stage, []):
                append_unique(merged[stage], technique)
    return merged


def render_applied_techniques(grouped: dict[str, list[str]]) -> list[str]:
    lines: list[str] = []
    for stage in FLOW_STAGE_ORDER:
        techniques = grouped.get(stage, [])
        if not techniques:
            continue
        lines.append(f"- {stage}: {', '.join(techniques)}")
    return lines


def decision_summary_lines(top_bets: list[Bet], mode: str, applied_entries: list[str] | None = None) -> list[str]:
    if not top_bets:
        return []
    count = len(top_bets)
    noun = "hypothesis" if count == 1 else "hypotheses"
    lines = [f"- shortlist-size: {count} prioritized {noun}"]
    lines.append(f"- recommended-next-step: Start with H1: {shorten(clean_phrase(top_bets[0].candidate.idea), 12)}")
    if applied_entries and any(entry.strip() == "meta::contextual parallel planning" for entry in applied_entries):
        lines.append(
            "- parallel-reflection: A bounded second-opinion plan was prepared because the brief looked dense enough to benefit from multiple passes."
        )
    if mode == "deep" and top_bets[0].deep_review:
        lines.append(f"- strongest-objection-first: {shorten(top_bets[0].deep_review.strongest_objection, 16)}")
    return lines


def hypotheses_section_title(top_bets: list[Bet]) -> str:
    if len(top_bets) == 1:
        return "Hypothesis To Test"
    return "Hypotheses To Test"


def print_hypotheses_to_test(
    top_bets: list[Bet],
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
    budget: str,
    mode: str,
) -> None:
    print(f"## {hypotheses_section_title(top_bets)}")
    verbose = budget != "low"
    for index, bet in enumerate(top_bets, start=1):
        bet_id = f"H{index}"
        print(f"### Hypothesis {bet_id}")
        print(f"- idea-ref: {bet.candidate.id}")
        print(f"- tradeoff-ref: {bet.matched_tradeoff.id}")
        if bet.matched_hook:
            print(f"- specificity-ref: {bet.matched_hook.id}")
        print(f"- concept: {bet.candidate.idea}")
        print(f"- hypothesis: {hypothesis_line(bet, audience, evaluation_axes)}")
        print(
            "- scorecard: "
            f"novelty={bet.novelty} "
            f"leverage={bet.leverage} "
            f"specificity={bet.specificity} "
            f"tradeoff-fitness={bet.tradeoff_fitness} "
            f"reusability={bet.reusability} "
            f"total={bet.total}"
        )
        if verbose and bet.candidate.lens:
            print(f"- lens: {bet.candidate.lens}")
        if verbose and bet.candidate.cluster_label:
            print(f"- cluster: {bet.candidate.cluster_id or bet.candidate.cluster_label}")
        if verbose and bet.axis_pressure:
            print(f"- axis-pressure: {', '.join(bet.axis_pressure)}")
        if verbose and bet.candidate.outlier:
            print("- status: preserve as outlier")
        print(f"- why: {why_line(bet, constraints, evaluation_axes)}")
        if verbose:
            print(f"- pressure: {pressure_line(bet)}")
        print(f"- cheap-test: {experiment_line(bet, audience, evaluation_axes)}")
        if mode == "deep" and bet.deep_review:
            print("- reasoning-mode: deep")
            print(
                "- deep-scorecard: "
                f"mechanism-coherence={bet.deep_review.mechanism_coherence} "
                f"disconfirmability={bet.deep_review.disconfirmability} "
                f"downside-severity={bet.deep_review.downside_severity}"
            )
            print(f"- mechanism: {bet.deep_review.mechanism}")
            print(f"- why-this-could-work: {bet.deep_review.why_this_could_work}")
            print(f"- strongest-objection: {bet.deep_review.strongest_objection}")
            print(f"- what-would-change-my-mind: {bet.deep_review.what_would_change_my_mind}")
            print(f"- decision-trigger: {bet.deep_review.decision_trigger}")
        primary = bet.selected_failure_dims[0] if bet.selected_failure_dims else "observability-gap"
        secondary = bet.selected_failure_dims[1] if len(bet.selected_failure_dims) > 1 else ""
        failure_summary = primary if not secondary else f"{primary} / {secondary}"
        print(f"- failure-signal: {failure_summary}")
        print(f"- failure-signal-1: {failure_signal_text(bet, primary, audience, constraints, evaluation_axes)}")
        if secondary:
            print(
                f"- failure-signal-2: "
                f"{failure_signal_text(bet, secondary, audience, constraints, evaluation_axes)}"
            )
        print()


def print_budget_packet(top_bets: list[Bet]) -> None:
    print("## Budget Packet")
    for index, bet in enumerate(top_bets, start=1):
        hook_ref = bet.matched_hook.id if bet.matched_hook else "-"
        cluster_ref = bet.candidate.cluster_id or "-"
        primary = bet.selected_failure_dims[0] if bet.selected_failure_dims else "-"
        secondary = bet.selected_failure_dims[1] if len(bet.selected_failure_dims) > 1 else "-"
        print(
            f"- H{index} | idea={bet.candidate.id} | cluster={cluster_ref} | "
            f"tradeoff={bet.matched_tradeoff.id} | specificity={hook_ref} | "
            f"failure={primary}/{secondary} | total={bet.total} | concept={shorten(bet.candidate.idea, 6)}"
        )
    print()


def print_failure_signals(
    top_bets: list[Bet],
    audience: list[str],
    constraints: list[str],
    evaluation_axes: list[str],
) -> None:
    print("## Failure Signals")
    for index, bet in enumerate(top_bets, start=1):
        primary = bet.selected_failure_dims[0] if bet.selected_failure_dims else "observability-gap"
        secondary = bet.selected_failure_dims[1] if len(bet.selected_failure_dims) > 1 else ""
        print(f"- H{index} primary ({primary}): {failure_signal_text(bet, primary, audience, constraints, evaluation_axes)}")
        if secondary:
            print(
                f"- H{index} secondary ({secondary}): "
                f"{failure_signal_text(bet, secondary, audience, constraints, evaluation_axes)}"
            )
    print()


def print_deep_critique_summary(top_bets: list[Bet]) -> None:
    print("## Deep Critique Summary")
    for index, bet in enumerate(top_bets, start=1):
        if not bet.deep_review:
            continue
        print(
            f"- H{index}: objection={shorten(bet.deep_review.strongest_objection, 16)} "
            f"| trigger={shorten(bet.deep_review.decision_trigger, 14)}"
        )
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a compound packet from ideation artifacts.")
    parser.add_argument("--brief", required=True)
    parser.add_argument("--clusters", required=True)
    parser.add_argument("--tradeoffs", required=True)
    parser.add_argument("--specificity")
    parser.add_argument("--axes")
    parser.add_argument("--budget", choices=("low", "medium", "high"), default="medium")
    parser.add_argument("--mode", choices=("standard", "deep"), default="standard")
    parser.add_argument("--top-k", type=int)
    parser.add_argument("--applied-technique", action="append", default=[])
    args = parser.parse_args()

    limits = BUDGET_LIMITS[args.budget]
    top_k = max(1, args.top_k or limits["bets"])

    brief_sections = {
        section_key: substantive_section_lines(args.brief, section_title)
        for section_title, section_key in SECTION_ORDER
    }
    if not any(brief_sections.values()):
        ensure_substantive_lines(args.brief, "brief lines", min_count=1)

    candidates = parse_candidates(args.clusters)
    if not candidates:
        raise SystemExit(
            f"No substantive cluster inputs found in {args.clusters}. "
            "Run clustering on real ideas before synthesis."
        )

    tradeoffs = parse_tradeoffs(args.tradeoffs)
    hooks = parse_specificity_hooks(args.specificity)
    axis_map = parse_axis_map(args.axes)
    applied_techniques = merge_applied_techniques(
        inferred_applied_techniques(hooks, tradeoffs, axis_map, args.mode),
        parse_applied_techniques(args.applied_technique),
    )

    goal_text = " ".join(brief_sections["goal"])
    evidence_text = " ".join(brief_sections["evidence"])
    evaluation_text = " ".join(brief_sections["evaluation axes"])

    bets = [
        build_bet(
            candidate,
            hooks,
            tradeoffs,
            goal_text,
            evidence_text,
            evaluation_text,
            audience=brief_sections["audience"],
            constraints=brief_sections["constraints"],
            evaluation_axes=brief_sections["evaluation axes"],
            evidence=brief_sections["evidence"],
            axis_map=axis_map,
        )
        for candidate in candidates
    ]
    top_bets = sorted(
        bets,
        key=lambda bet: (
            bet.total,
            bet.specificity,
            bet.novelty,
            bet.tradeoff_fitness,
            bet.goal_overlap,
            bet.evidence_overlap,
        ),
        reverse=True,
    )[:top_k]
    select_failure_dimensions(top_bets)
    if args.mode == "deep":
        attach_deep_reviews(
            top_bets,
            audience=brief_sections["audience"],
            constraints=brief_sections["constraints"],
            evaluation_axes=brief_sections["evaluation axes"],
            evidence=brief_sections["evidence"],
        )

    print("# Compound Packet\n")
    print_section("Applied Techniques", render_applied_techniques(applied_techniques))
    print_section("Decision Summary", decision_summary_lines(top_bets, args.mode, args.applied_technique))
    print_hypotheses_to_test(
        top_bets,
        audience=brief_sections["audience"],
        constraints=brief_sections["constraints"],
        evaluation_axes=brief_sections["evaluation axes"],
        budget=args.budget,
        mode=args.mode,
    )

    framed_problem: list[str] = []
    for section_title, section_key in SECTION_ORDER:
        framed_problem.extend(format_brief_section(section_title, brief_sections[section_key]))
    print_section("Framed Problem", framed_problem[: limits["framed"]])

    print_section("Strong Clusters", render_strong_clusters(candidates, limits["clusters"]))

    if hooks:
        hook_lines = []
        for hook in hooks[: limits["hooks"]]:
            signal_text = ",".join(hook.signals) if hook.signals else "generic"
            line = (
                f"- {hook.id} | idea={hook.idea_ref or '-'} | score={hook.score} "
                f"| signals={signal_text} | text={hook.text}"
            )
            if hook.support:
                line += f" | support={hook.support}"
            hook_lines.append(line)
        print_section("Idiosyncratic Hooks", hook_lines)

    print_section(
        "Tradeoffs And Contradictions",
        [f"- {tradeoff.id} | {tradeoff.summary()}" for tradeoff in tradeoffs[: limits["clusters"]]],
    )

    print("## Cheapest Tests")
    for bet in top_bets:
        print(f"- {experiment_line(bet, brief_sections['audience'], brief_sections['evaluation axes'])}")
    print("- Record which contradiction breaks first before adding scope.")
    print()

    print_failure_signals(
        top_bets,
        audience=brief_sections["audience"],
        constraints=brief_sections["constraints"],
        evaluation_axes=brief_sections["evaluation axes"],
    )
    if args.mode == "deep":
        print_deep_critique_summary(top_bets)

    print_section(
        "Open Questions",
        open_questions(top_bets, brief_sections["constraints"], brief_sections["evidence"]),
    )
    print_budget_packet(top_bets)


if __name__ == "__main__":
    main()
