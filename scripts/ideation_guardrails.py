#!/usr/bin/env python3
from __future__ import annotations

import re
from pathlib import Path

REF_PATTERN = re.compile(r"^[A-Z][0-9]+$")

PLACEHOLDER_TEXTS = {
    "what outcome should exist if this session works?",
    "who changes behavior if the idea lands?",
    "what must stay true?",
    "what should we avoid optimizing for?",
    "what tensions already exist?",
    "what makes one idea better than another here?",
    "what facts, patterns, or lived experience should shape the search?",
    "which axis is missing from the current brief?",
    "what are we treating as obvious without proof?",
    "which low-frequency detail should stay in the system?",
    "what feels strange but promising?",
    "what will probably not work?",
    "improve | worsens | why this matters | metric",
    "speed of drafting | confidence in accuracy | rushing lowers trust | time-to-first-draft",
    "why does this low-frequency detail exist?",
    "generate an idea that makes this edge case a first-class design input.",
    "what product or workflow exists only if both sources stay true at once?",
    "what new tension appears because of this fusion?",
    "use one line per contradiction:",
    "example:",
}

PLACEHOLDER_PATTERNS = (
    re.compile(r"^generate three ideas if '.+' is only conditionally true\.$", re.IGNORECASE),
)

EXPECTED_BRIEF_SECTIONS = {
    "goal",
    "audience",
    "constraints",
    "anti-goals",
    "tradeoffs to watch",
    "evaluation axes",
    "evidence",
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def strip_bullet(text: str) -> str:
    return re.sub(r"^[-*]\s+", "", text.strip())


def make_ref(prefix: str, index: int) -> str:
    return f"{prefix.upper()}{index}"


def looks_like_ref(text: str) -> bool:
    return bool(REF_PATTERN.match(text.strip()))


def split_ref_text(text: str, prefix: str, index: int) -> tuple[str, str]:
    stripped = text.strip()
    if "::" in stripped:
        left, right = [part.strip() for part in stripped.split("::", 1)]
        if looks_like_ref(left) and right:
            return left, right
    return make_ref(prefix, index), stripped


def normalize_heading(text: str) -> str:
    return normalize(text).lower()


def is_placeholder_text(text: str) -> bool:
    normalized = normalize(strip_bullet(text)).lower()
    if normalized in PLACEHOLDER_TEXTS:
        return True
    return any(pattern.match(normalized) for pattern in PLACEHOLDER_PATTERNS)


def is_empty_field(line: str) -> bool:
    return bool(re.match(r"^-?\s*[A-Za-z][A-Za-z0-9 -]*:\s*$", line.strip()))


def is_placeholder_line(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    if stripped.startswith("#"):
        return True
    if is_empty_field(stripped):
        return True
    if is_placeholder_text(stripped):
        return True
    return False


def is_substantive_text(text: str) -> bool:
    stripped = text.strip()
    return bool(stripped) and not is_placeholder_line(stripped)


def substantive_lines(path: Path | str) -> list[str]:
    source = Path(path)
    return [
        line.strip()
        for line in source.read_text(encoding="utf-8").splitlines()
        if is_substantive_text(line)
    ]


def ensure_substantive_lines(path: Path | str, label: str, min_count: int = 1) -> list[str]:
    lines = substantive_lines(path)
    if len(lines) < min_count:
        raise SystemExit(
            f"No substantive {label} found in {Path(path)}. "
            "Fill the template placeholders before running this skill."
        )
    return lines


def iter_bullet_blocks(path: Path | str) -> list[list[str]]:
    blocks: list[list[str]] = []
    current: list[str] = []

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        if raw_line.startswith(("- ", "* ")):
            if current:
                blocks.append(current)
            current = [raw_line[2:].strip()]
            continue
        if current and (raw_line.startswith("  ") or raw_line.startswith("\t")):
            current.append(raw_line.strip())
            continue
        if current and not raw_line.strip():
            continue
        if current:
            blocks.append(current)
            current = []

    if current:
        blocks.append(current)

    return blocks


def parse_field_block(block: list[str]) -> tuple[dict[str, str], list[str]]:
    fields: dict[str, str] = {}
    plain_lines: list[str] = []

    for raw_line in block:
        stripped = raw_line.strip()
        if not stripped or is_placeholder_line(stripped):
            continue
        if ":" in stripped:
            key, value = stripped.split(":", 1)
            cleaned_value = value.strip()
            if cleaned_value and is_substantive_text(cleaned_value):
                fields[key.strip().lower()] = cleaned_value
            continue
        plain_lines.append(stripped)

    return fields, plain_lines


def extract_candidate_items(path: Path | str) -> list[str]:
    items: list[str] = []
    seen: set[str] = set()

    for record in parse_idea_records(path):
        item = record["idea"]
        lens = record.get("lens", "")
        why_now = record.get("why_now", "")
        if lens:
            item = f"{item} [lens: {lens}]"
        if why_now:
            item = f"{item} [why-now: {why_now}]"
        if item not in seen:
            items.append(item)
            seen.add(item)

    if items:
        return items

    for block in iter_bullet_blocks(path):
        fields, plain_lines = parse_field_block(block)
        item = ""
        for key in (
            "signal",
            "assumption",
            "inversion",
            "hypothesis",
            "idea-seed",
            "new-mechanism",
            "new-concept",
            "source-a",
            "source-b",
        ):
            if key in fields:
                item = fields[key]
                break
        if not item and plain_lines:
            item = plain_lines[0]
        if item and item not in seen:
            items.append(item)
            seen.add(item)

    return items


def parse_markdown_sections(path: Path | str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current: str | None = None

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("## "):
            current = normalize_heading(stripped[3:])
            sections.setdefault(current, [])
            continue
        if stripped.startswith("# "):
            continue
        if current is not None:
            sections.setdefault(current, []).append(raw_line.rstrip())

    return sections


def substantive_section_lines(path: Path | str, heading: str) -> list[str]:
    sections = parse_markdown_sections(path)
    return [
        line.strip()
        for line in sections.get(normalize_heading(heading), [])
        if is_substantive_text(line)
    ]


def _parse_idea_bank_records(path: Path | str, prefix: str) -> list[dict[str, object]]:
    sections = {name.lower(): [] for name in ("raw ideas", "outliers worth saving", "failure modes")}
    current_section = ""
    current_block: list[str] = []
    current_block_section = ""

    def flush_block() -> None:
        if not current_block:
            return
        sections.setdefault(current_block_section, []).append(list(current_block))
        current_block.clear()

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("## "):
            flush_block()
            current_section = stripped[3:].strip().lower()
            current_block_section = ""
            continue
        if raw_line.startswith(("- ", "* ")):
            flush_block()
            current_block_section = current_section
            current_block = [raw_line[2:].strip()]
            continue
        if current_block and (raw_line.startswith("  ") or raw_line.startswith("\t")):
            current_block.append(raw_line.strip())
            continue
        if current_block and not stripped:
            continue
        flush_block()

    flush_block()

    records: list[dict[str, object]] = []
    next_index = 1

    for block in sections.get("raw ideas", []):
        fields, plain_lines = parse_field_block(block)
        idea = fields.get("idea") or (plain_lines[0] if plain_lines else "")
        if not idea:
            continue
        ref = fields.get("id") or fields.get("idea-ref") or make_ref(prefix, next_index)
        next_index += 1
        records.append(
            {
                "id": ref,
                "idea": idea,
                "lens": fields.get("lens", ""),
                "why_now": fields.get("why now", ""),
                "cluster_label": "",
                "cluster_id": "",
                "outlier": False,
                "source_section": "raw ideas",
            }
        )

    for block in sections.get("outliers worth saving", []):
        fields, plain_lines = parse_field_block(block)
        idea = fields.get("idea") or fields.get("idea-seed") or (plain_lines[0] if plain_lines else "")
        if not idea:
            continue
        ref = fields.get("id") or fields.get("idea-ref") or make_ref(prefix, next_index)
        next_index += 1
        records.append(
            {
                "id": ref,
                "idea": idea,
                "lens": fields.get("lens", ""),
                "why_now": fields.get("why now", ""),
                "cluster_label": "outlier",
                "cluster_id": "",
                "outlier": True,
                "source_section": "outliers worth saving",
            }
        )

    return records


def _parse_cluster_report_records(path: Path | str, prefix: str) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    seen_refs: set[str] = set()
    seen_ideas: set[str] = set()
    current_label = ""
    current_cluster_id = ""
    next_index = 1
    current_member: dict[str, object] | None = None

    def flush_member() -> None:
        nonlocal current_member
        if current_member:
            ref = str(current_member.get("id", "")).strip()
            idea = str(current_member.get("idea", "")).strip()
            if ref and ref in seen_refs:
                current_member = None
                return
            if idea and idea in seen_ideas:
                current_member = None
                return
            records.append(current_member)
            if ref:
                seen_refs.add(ref)
            if idea:
                seen_ideas.add(idea)
            current_member = None

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("## Cluster ") and ":" in stripped:
            flush_member()
            current_label = stripped.split(":", 1)[1].strip()
            current_cluster_id = ""
            continue
        if stripped.startswith("## Singletons Worth Reviewing"):
            flush_member()
            current_label = "singleton"
            current_cluster_id = ""
            continue
        if stripped.startswith("- cluster-id:"):
            flush_member()
            current_cluster_id = stripped.split(":", 1)[1].strip()
            continue
        if stripped.startswith("- size:") or not current_label:
            continue
        if stripped.startswith("- "):
            flush_member()
            payload = stripped[2:].strip()
            if is_placeholder_text(payload):
                continue
            if payload.startswith("member:"):
                payload = payload.split(":", 1)[1].strip()
            ref, idea = split_ref_text(payload, prefix, next_index)
            next_index += 1
            current_member = {
                "id": ref,
                "idea": idea,
                "lens": "",
                "why_now": "",
                "cluster_label": current_label,
                "cluster_id": current_cluster_id,
                "outlier": current_label.lower() == "outlier",
                "source_section": "cluster report",
            }
            continue
        if current_member and (raw_line.startswith("  ") or raw_line.startswith("\t")) and ":" in stripped:
            key, value = stripped.split(":", 1)
            cleaned = value.strip()
            if cleaned and is_substantive_text(cleaned):
                normalized_key = key.strip().lower().replace("-", "_")
                current_member[normalized_key] = cleaned

    flush_member()

    return records


def _parse_generic_idea_records(path: Path | str, prefix: str) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    next_index = 1
    for block in iter_bullet_blocks(path):
        fields, plain_lines = parse_field_block(block)
        idea = ""
        for key in ("idea", "signal", "assumption", "inversion", "hypothesis", "idea-seed", "new-mechanism"):
            if key in fields:
                idea = fields[key]
                break
        if not idea and plain_lines:
            payload = plain_lines[0]
            ref, idea = split_ref_text(payload, prefix, next_index)
        else:
            ref = fields.get("id") or fields.get("idea-ref") or make_ref(prefix, next_index)
        if not idea:
            continue
        next_index += 1
        records.append(
            {
                "id": ref,
                "idea": idea,
                "lens": fields.get("lens", ""),
                "why_now": fields.get("why now", ""),
                "cluster_label": fields.get("cluster", ""),
                "cluster_id": fields.get("cluster-id", ""),
                "outlier": fields.get("status", "").lower() == "outlier",
                "source_section": "generic",
            }
        )
    return records


def parse_idea_records(path: Path | str, prefix: str = "I") -> list[dict[str, object]]:
    cluster_records = _parse_cluster_report_records(path, prefix)
    if cluster_records:
        return cluster_records

    idea_bank_records = _parse_idea_bank_records(path, prefix)
    if idea_bank_records:
        return idea_bank_records

    return _parse_generic_idea_records(path, prefix)
