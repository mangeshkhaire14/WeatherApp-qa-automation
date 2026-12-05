"""UC-05: deterministic checks on a generated test plan.

Checks: every template section is present and not empty; every scope or scenario item
cites a requirement or story ID; every number with a unit and every date in the plan
also appears in a source document (so an invented figure is flagged); and decisions
still open are counted, not filled in.
"""

from __future__ import annotations

import re
from typing import Any

from qa_pipeline.requirement_quality import REQUIRED_PLAN_SECTIONS

# Headings are matched after lower-casing. Each required section maps to the heading text in the plan.
ID_PATTERN = re.compile(r"\b(?:FR|NFR|AC|US|REQ)[- ]?\d+\b|\b[A-Z]{2,6}-\d+\b")
SUT_FILE_REF = re.compile(r"[\w./-]+\.(?:py|md|html|js|css|json|yml|yaml)#L\d+")
EDGE_CASE_REF = re.compile(r"edge case[^:)]*:\s*([^)]+)", re.IGNORECASE)
ITEM_PATTERN = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+(?P<body>.+)$")
UNIT_NUMBER = re.compile(
    r"(?<![\w.])(\d+(?:\.\d+)?)\s*"
    r"(?:%|ms|s|sec|seconds?|px|minutes?|min|hours?|h|days?|MB|GB|KB|°C|°F|km/h|concurrent|users?)(?![\w])",
    re.IGNORECASE,
)
DATE_PATTERN = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
DECISION_PATTERN = re.compile(r"decision needed", re.IGNORECASE)
ITEM_SECTIONS = {"scope", "test scenarios"}
SKIPPED_FOR_FACTS = {"meta"}


def _has_valid_reference(body: str, source_lower: str) -> bool:
    """An item is traceable when it cites a requirement or story ID, a SUT file and line,
    or an edge-case name that appears in the source documents."""
    if ID_PATTERN.search(body) or SUT_FILE_REF.search(body):
        return True
    edge = EDGE_CASE_REF.search(body)
    return bool(edge) and edge.group(1).strip().lower() in source_lower


def _sections(markdown: str) -> dict[str, list[str]]:
    """Map lower-cased heading text to the body lines under it."""
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in markdown.splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if match:
            current = re.sub(r"\s+", " ", match.group(1).strip().lower())
            sections.setdefault(current, [])
        elif current is not None:
            sections[current].append(line)
    return sections


def plan_checks(markdown: str, sources: dict[str, str]) -> dict[str, Any]:
    sections = _sections(markdown)
    missing = [name for name in REQUIRED_PLAN_SECTIONS if name not in sections]
    empty = [name for name in REQUIRED_PLAN_SECTIONS if name in sections and not any(line.strip() for line in sections[name])]

    source_blob = "\n".join(sources.values())
    source_lower = source_blob.lower()

    items_without_id: list[str] = []
    for name in ITEM_SECTIONS:
        for line in sections.get(name, []):
            match = ITEM_PATTERN.match(line)
            if match and not _has_valid_reference(match.group("body"), source_lower):
                items_without_id.append(match.group("body").strip())

    source_numbers = set(re.findall(r"\d+(?:\.\d+)?", source_blob))
    source_dates = set(DATE_PATTERN.findall(source_blob))

    unsourced_numbers: list[str] = []
    unsourced_dates: list[str] = []
    for name, body in sections.items():
        if name in SKIPPED_FOR_FACTS:
            continue
        for line in body:
            if line.lstrip().lower().startswith("- generated:"):
                continue
            for number in UNIT_NUMBER.findall(line):
                if number not in source_numbers:
                    unsourced_numbers.append(number)
            for date in DATE_PATTERN.findall(line):
                if date not in source_dates:
                    unsourced_dates.append(date)

    decisions_open = sum(len(DECISION_PATTERN.findall(line)) for body in sections.values() for line in body)
    complete = not (missing or empty or items_without_id or unsourced_numbers or unsourced_dates)

    return {
        "complete": complete,
        "missing_sections": missing,
        "empty_sections": empty,
        "items_without_story_id": items_without_id,
        "unsourced_numbers": sorted(set(unsourced_numbers)),
        "unsourced_dates": sorted(set(unsourced_dates)),
        "decisions_open_count": decisions_open,
    }
