"""UC-01: requirement testability and ambiguity review.

Rule-based checks (vague terms, measurability) are computed here. Model judgments
(testability score, ambiguous phrases, open questions, rewrites) come from the
requirement-analyst subagent and are merged only when each quoted phrase is found
verbatim in the requirement text. Rejected judgments are kept in the output, with a reason.
"""

from __future__ import annotations

import re
from typing import Any

from evals.uc01.score import find_vague_terms
from qa_pipeline.grounding import check_findings, normalize_space

REQUIREMENT_ID = re.compile(
    r"^\s*(?P<id>[A-Za-z][A-Za-z0-9]{0,9}-?\d+)(?:\s*\([^)]*\))?\s*[:.)-]\s*(?P<text>.+?)\s*$"
)
HEADING = re.compile(r"^\s*#")
BULLET = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+")


def parse_requirements(text: str, source_id: str) -> list[dict[str, Any]]:
    """Return one entry per requirement line.

    A line such as 'FR-1: The page shows X' keeps its ID. Other non-heading lines get
    REQ-<line number>. Every entry carries a source_ref of the form source_id#L<n>.
    """
    requirements: list[dict[str, Any]] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip() or HEADING.match(raw) or raw.strip().startswith("```"):
            continue
        line = BULLET.sub("", raw, count=1).strip()
        if not line:
            continue
        match = REQUIREMENT_ID.match(line)
        requirement_id = match.group("id").upper() if match else f"REQ-{number}"
        body = match.group("text") if match else line
        requirements.append(
            {
                "requirement_id": requirement_id,
                "text": body,
                "source_ref": f"{source_id}#L{number}",
            }
        )
    return requirements


def rule_based_findings(text: str) -> dict[str, Any]:
    vague_terms = find_vague_terms(text)
    return {"vague_terms": vague_terms, "vague_word_count": len(vague_terms)}


def merge_model_judgment(requirement: dict[str, Any], judgment: dict[str, Any] | None) -> dict[str, Any]:
    """Build one output entry. Model phrases and open questions are kept only when grounded."""
    text = requirement["text"]
    rule = rule_based_findings(text)
    entry: dict[str, Any] = {
        "requirement_id": requirement["requirement_id"],
        "source_ref": requirement["source_ref"],
        "text": text,
        "rule_based": rule,
    }

    if judgment is None:
        entry["model"] = {"status": "not_run", "testability_score": 0, "ambiguous_phrases": [], "open_questions": [],
                          "missing_acceptance_criteria": False, "suggested_rewrite": "", "rewrite_status": "none"}
        entry["rejected_findings"] = []
        entry["decisions_needed"] = bool(rule["vague_terms"])
        return entry

    phrases, rejected_phrases = check_findings(judgment.get("ambiguous_phrases", []), text, quote_key="quote")
    score = judgment.get("testability_score", 0)
    if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 5:
        score = 0
    rewrite = str(judgment.get("suggested_rewrite", "") or "").strip()
    rewrite_grounded = bool(rewrite) and normalize_space(rewrite) != normalize_space(text)
    open_questions = [str(item).strip() for item in judgment.get("open_questions", []) if str(item).strip()]
    missing_ac = bool(judgment.get("missing_acceptance_criteria", False))

    entry["model"] = {
        "status": "scored",
        "testability_score": score,
        "ambiguous_phrases": [{"phrase": item["phrase"], "quote": item["quote"]} for item in phrases],
        "open_questions": open_questions,
        "missing_acceptance_criteria": missing_ac,
        "suggested_rewrite": rewrite if rewrite_grounded else "",
        "rewrite_status": "proposal" if rewrite_grounded else "none",
    }
    entry["rejected_findings"] = [{"kind": "ambiguous_phrase", **item} for item in rejected_phrases]
    entry["decisions_needed"] = bool(rule["vague_terms"] or phrases or open_questions or missing_ac)
    return entry


def build_review(
    ticket: str,
    source: str,
    source_id: str,
    text: str,
    judgments: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    judgments = judgments or {}
    requirements = parse_requirements(text, source_id)
    entries = [merge_model_judgment(item, judgments.get(item["requirement_id"])) for item in requirements]
    return {
        "ticket": ticket,
        "source": source,
        "requirements": entries,
        "summary": {
            "requirement_count": len(entries),
            "decisions_needed_count": sum(entry["decisions_needed"] for entry in entries),
            "rejected_finding_count": sum(len(entry["rejected_findings"]) for entry in entries),
            "model_scored_count": sum(entry["model"]["status"] == "scored" for entry in entries),
        },
    }
