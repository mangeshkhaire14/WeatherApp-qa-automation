"""Deterministic requirement ambiguity and test-plan completeness checks."""

from __future__ import annotations

import re
from typing import Any

from evals.uc01.score import find_vague_terms

# Section headings from the EPAM STLC template's Phase 1 skill (stlc-test-plan, Step 4).
REQUIRED_PLAN_SECTIONS = (
    "scope",
    "test scenarios",
    "environments",
    "test data",
    "test types in scope",
    "risk areas",
    "regression scope",
    "nfrs",
    "exit criteria",
    "open questions",
)


def analyze_requirement(story: str) -> dict[str, Any]:
    vague_terms = find_vague_terms(story)
    return {
        "vague_terms": vague_terms,
        "vague_word_count": len(vague_terms),
        "decisions_needed": bool(vague_terms),
    }


def missing_test_plan_sections(markdown: str) -> list[str]:
    headings = {
        re.sub(r"\s+", " ", heading.strip().lower())
        for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", markdown, flags=re.MULTILINE)
    }
    return [section for section in REQUIRED_PLAN_SECTIONS if section not in headings]
