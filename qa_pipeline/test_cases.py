"""Phase 2 checks for test cases (template shape). Deterministic; the author proposes, these rules decide.

Checks:
- IDs follow <TICKET>-TC-<3 digits> and are unique.
- Every requirement ID from the Phase 1 review is traced by at least one case, or listed in decisions_needed.
- Cases that trace to a requirement the demo mode cannot reach (listed in NOT_TESTABLE_DEMO) must use
  status not_tested_demo_mode. No planned case may trace to them.
- Steps are numbered 1..n in order. Titles are under 80 characters. Tags are from the taxonomy.
- Reuse decision is 'new' while no regression suite is configured.
- Numbers with a unit in a case (for example '2 seconds') appear in the sources.
"""

from __future__ import annotations

import re
from typing import Any

TAGS = {"functional", "api", "ui", "negative", "performance", "smoke", "regression", "e2e"}
NUMBER_WITH_UNIT = re.compile(r"\b\d+(?:\.\d+)?\s*(?:seconds?|minutes?|hours?|ms|%)", re.IGNORECASE)


def check_cases(
    doc: dict[str, Any],
    ticket: str,
    requirement_ids: list[str],
    not_testable_demo: set[str],
    sources_text: str,
) -> dict[str, Any]:
    id_pattern = re.compile(rf"^{re.escape(ticket)}-TC-\d{{3}}$")
    errors: list[str] = []
    seen_ids: set[str] = set()
    traced: set[str] = set()
    decisions = set(doc.get("decisions_needed", []))

    for case in doc.get("cases", []):
        cid = case.get("id", "")
        if not id_pattern.match(cid):
            errors.append(f"{cid or '(no id)'}: id must match {ticket}-TC-<3 digits>")
        if cid in seen_ids:
            errors.append(f"{cid}: duplicate id")
        seen_ids.add(cid)

        if len(case.get("title", "")) >= 80:
            errors.append(f"{cid}: title is 80 characters or more")
        numbers = [step.get("n") for step in case.get("steps", [])]
        if numbers != list(range(1, len(numbers) + 1)):
            errors.append(f"{cid}: steps must be numbered 1..n in order")
        for tag in case.get("tags", []):
            if tag not in TAGS:
                errors.append(f"{cid}: tag {tag!r} is not in the taxonomy")
        if case.get("reuse_decision") != "new":
            errors.append(f"{cid}: reuse_decision must be 'new' (no regression suite configured)")

        text = " ".join([case.get("title", ""), case.get("expected", "")]
                        + [s.get("action", "") + " " + s.get("data", "") for s in case.get("steps", [])])
        for number in NUMBER_WITH_UNIT.findall(text):
            if normalise(number) not in normalise(sources_text):
                errors.append(f"{cid}: '{number}' is not in the sources")

        refs = set(case.get("traceability", []))
        traced |= refs
        touches_untestable = bool(refs & not_testable_demo)
        if touches_untestable and case.get("status") != "not_tested_demo_mode":
            errors.append(f"{cid}: traces to demo-untestable requirement but status is not 'not_tested_demo_mode'")
        if not touches_untestable and case.get("status") == "not_tested_demo_mode":
            errors.append(f"{cid}: status not_tested_demo_mode but traces to no demo-untestable requirement")

    uncovered = [rid for rid in requirement_ids if rid not in traced and not _decided(rid, decisions)]
    for rid in uncovered:
        errors.append(f"{rid}: no case traces to this requirement and it is not in decisions_needed")
    unknown = sorted(traced - set(requirement_ids))
    for rid in unknown:
        errors.append(f"{rid}: traceability refers to a requirement that is not in the review")

    return {
        "valid": not errors,
        "case_count": len(doc.get("cases", [])),
        "covered_requirements": sorted(traced & set(requirement_ids)),
        "uncovered_requirements": uncovered,
        "errors": errors,
    }


def _decided(requirement_id: str, decisions: set[str]) -> bool:
    """A requirement counts as decided when a decision names its ID as a whole word."""
    pattern = re.compile(rf"(?<![A-Za-z0-9-]){re.escape(requirement_id)}(?![A-Za-z0-9-])")
    return any(pattern.search(item) for item in decisions)


def normalise(text: str) -> str:
    return re.sub(r"\s+", "", text).lower()
