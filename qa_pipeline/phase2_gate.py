"""Phase 2 gate: validate test cases and their Phase 3 review for one ticket.

Checks, all required:
- ph2_test_cases.json validates against the ph2 schema.
- The cases pass check_cases (traceability, numbering, tags, sources, demo-untestable rules).
- No case is blocked_decision.
- A Phase 3 review.json exists, validates against the review schema, is not reject, and its
  cases_sha256 equals the SHA-256 of the current cases file (a stale review fails).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from qa_pipeline.schema_validation import validate_instance
from qa_pipeline.test_cases import check_cases

SCHEMAS_DIR = Path(__file__).resolve().parents[1] / "schemas"
CASES_PATH = Path("ph01-test-case-author") / "ph2_test_cases.json"
REVIEW_PATH = Path("ph03-test-case-reviewer") / "review.json"


def _schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


def _load_json(path: Path) -> tuple[Any, list[str]]:
    if not path.is_file():
        return None, ["file missing"]
    try:
        return json.loads(path.read_text(encoding="utf-8")), []
    except json.JSONDecodeError as exc:
        return None, [f"invalid JSON: {exc}"]


def validate_cases(folder: Path, ticket: str, not_testable_demo: set[str]) -> dict[str, Any]:
    """Validate the cases file and return its result, including the file's SHA-256."""
    path = folder / CASES_PATH
    doc, errors = _load_json(path)
    if doc is None:
        return {"valid": False, "errors": errors, "sha256": ""}
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    errors = validate_instance(doc, _schema("ph2"))
    requirement_ids = _requirement_ids(folder)
    sources = "\n".join(
        p.read_text(encoding="utf-8", errors="replace")
        for p in sorted((folder / "inputs").glob("*")) if p.is_file()
    )
    checked = check_cases(doc, ticket, requirement_ids, not_testable_demo, sources)
    errors = errors + checked["errors"]
    blocked = [case["id"] for case in doc.get("cases", []) if case.get("status") == "blocked_decision"]
    if blocked:
        errors.append(f"blocked_decision cases remain: {blocked}")
    return {
        "valid": not errors,
        "errors": errors,
        "sha256": sha,
        "case_count": checked["case_count"],
        "uncovered_requirements": checked["uncovered_requirements"],
        "blocked_cases": blocked,
    }


def _requirement_ids(folder: Path) -> list[str]:
    review, _ = _load_json(folder / "requirement-review.json")
    if not review:
        return []
    return [item["requirement_id"] for item in review.get("requirements", [])]


def validate_review(folder: Path, cases_sha: str) -> dict[str, Any]:
    """Validate the Phase 3 review: schema, verdict not reject, and bound to the current cases file."""
    path = folder / REVIEW_PATH
    review, errors = _load_json(path)
    if review is None:
        return {"valid": False, "errors": errors, "status": None}
    errors = validate_instance(review, _schema("review"))
    status = review.get("status")
    if status == "reject":
        errors.append("review status is reject; the Phase 3 loop must end with approve or approve_with_concerns")
    if not review.get("cases_sha256"):
        errors.append("review has no cases_sha256; re-run scripts.review_test_cases")
    elif cases_sha and review["cases_sha256"] != cases_sha:
        errors.append("review is stale: cases_sha256 does not match the current cases file; re-run the Phase 3 review")
    return {"valid": not errors, "errors": errors, "status": status}


def validate_ticket(artifact_root: Path, ticket: str, not_testable_demo: set[str]) -> dict[str, Any]:
    folder = artifact_root / ticket
    cases = validate_cases(folder, ticket, not_testable_demo)
    review = validate_review(folder, cases.get("sha256", ""))
    return {
        "ticket": ticket,
        "passed": cases["valid"] and review["valid"],
        "not_testable_demo": sorted(not_testable_demo),
        "cases": cases,
        "review": review,
    }
