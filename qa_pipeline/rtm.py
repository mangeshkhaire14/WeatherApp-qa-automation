"""Build a requirement traceability matrix without counting inferred links as covered."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

STOP_WORDS = {"a", "an", "and", "as", "for", "in", "is", "of", "or", "the", "to", "when", "with"}


def _tokens(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP_WORDS and len(word) > 2}


def build_rtm(
    requirements: list[dict[str, Any]],
    cases: list[dict[str, Any]],
    *,
    inference_threshold: float = 0.25,
) -> dict[str, Any]:
    requirement_by_id = {item["requirement_id"]: item for item in requirements}
    exact_links: dict[str, list[str]] = defaultdict(list)
    inferred_links: dict[str, list[str]] = defaultdict(list)
    unknown_refs: list[dict[str, str]] = []

    for case in cases:
        case_id = str(case.get("case_id", "unknown"))
        refs = case.get("requirement_ids")
        if refs is None:
            single_ref = case.get("requirement_id")
            refs = [single_ref] if single_ref else []
        for requirement_id in refs:
            if requirement_id in requirement_by_id:
                exact_links[requirement_id].append(case_id)
            elif requirement_id:
                unknown_refs.append({"case_id": case_id, "requirement_id": str(requirement_id)})

        case_text = " ".join(str(case.get(field, "")) for field in ("title", "summary", "steps", "expected_result"))
        case_tokens = _tokens(case_text)
        if not case_tokens:
            continue
        for requirement in requirements:
            req_id = requirement["requirement_id"]
            req_tokens = _tokens(str(requirement.get("text", "")))
            union = case_tokens | req_tokens
            similarity = len(case_tokens & req_tokens) / len(union) if union else 0.0
            if similarity >= inference_threshold:
                inferred_links[req_id].append(case_id)

    rows = []
    for requirement in requirements:
        req_id = requirement["requirement_id"]
        exact = sorted(set(exact_links[req_id]))
        inferred = sorted(set(inferred_links[req_id]) - set(exact))
        rows.append(
            {
                "requirement_id": req_id,
                "exact_case_ids": exact,
                "inferred_candidate_case_ids": inferred,
                "covered": bool(exact),
                "status": "exact" if exact else "inferred_only" if inferred else "gap",
            }
        )

    covered = sum(row["covered"] for row in rows)
    return {
        "requirements": rows,
        "exact_coverage_count": covered,
        "requirement_count": len(rows),
        "exact_coverage_ratio": round(covered / len(rows), 4) if rows else 0.0,
        "unknown_requirement_refs": unknown_refs,
    }
