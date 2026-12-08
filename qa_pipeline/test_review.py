"""Phase 3 verdict for test-case review, using the template's rules (qa-reviewer agent).

Verdict rules (code decides; the reviewer proposes findings only):
- approve: no finding.
- approve_with_concerns: concerns (medium or low) only, one or two.
- reject: any critical or high finding, or three or more concerns.
- Iteration cap: from iteration 3, a reject becomes approve_with_concerns, with cap_applied set, so the pipeline can advance.
Every finding must cite a case ID or a requirement ID that exists in the cases or the review.
"""

from __future__ import annotations

from typing import Any

BLOCKING = {"critical", "high"}
CONCERN = {"medium", "low"}


def verdict(findings: list[dict[str, Any]], iteration: int) -> tuple[str, str]:
    """Return (status, cap_applied). cap_applied is '' unless the iteration cap changed the result."""
    severities = [item["severity"] for item in findings]
    concerns = sum(1 for s in severities if s in CONCERN)
    if any(s in BLOCKING for s in severities):
        status = "reject"
    elif concerns >= 3:
        status = "reject"
    elif concerns > 0:
        status = "approve_with_concerns"
    else:
        status = "approve"
    if status == "reject" and iteration >= 3:
        return "approve_with_concerns", "iteration cap: reject changed to approve_with_concerns at iteration 3 or later"
    return status, ""


def check_references(findings: list[dict[str, Any]], case_ids: set[str], requirement_ids: set[str]) -> list[str]:
    known = case_ids | requirement_ids
    errors = []
    for item in findings:
        for ref in item.get("source_refs", []):
            if ref not in known:
                errors.append(f"finding cites unknown reference {ref!r}")
    return errors
