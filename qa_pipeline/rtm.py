"""UC-06: requirement traceability matrix and gap finder.

Coverage is decided only by exact links (an ID in the test case). Keyword similarity and
model-proposed links are kept as inferred candidates with a confidence value, and never
make a requirement covered. Orphan tests are cases with no exact requirement link.
"""

from __future__ import annotations

import csv
import io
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
    model_links: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    requirement_by_id = {item["requirement_id"]: item for item in requirements}
    exact_links: dict[str, list[str]] = defaultdict(list)
    inferred_links: dict[str, list[str]] = defaultdict(list)
    unknown_refs: list[dict[str, str]] = []
    case_ids_with_exact: set[str] = set()
    all_case_ids: list[str] = []

    for case in cases:
        case_id = str(case.get("case_id", "unknown"))
        all_case_ids.append(case_id)
        refs = case.get("requirement_ids")
        if refs is None:
            single_ref = case.get("requirement_id")
            refs = [single_ref] if single_ref else []
        for requirement_id in refs:
            if requirement_id in requirement_by_id:
                exact_links[requirement_id].append(case_id)
                case_ids_with_exact.add(case_id)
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

    model_candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)
    rejected_model_links: list[dict[str, Any]] = []
    case_id_set = set(all_case_ids)
    for link in model_links or []:
        case_id = str(link.get("case_id", ""))
        req_id = str(link.get("requirement_id", ""))
        confidence = link.get("confidence", 0)
        if case_id not in case_id_set or req_id not in requirement_by_id:
            rejected_model_links.append({**link, "reason": "unknown case or requirement id"})
        elif not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= confidence <= 1:
            rejected_model_links.append({**link, "reason": "confidence must be between 0 and 1"})
        else:
            model_candidates[req_id].append({"case_id": case_id, "confidence": float(confidence),
                                             "reason": str(link.get("reason", ""))})

    rows = []
    for requirement in requirements:
        req_id = requirement["requirement_id"]
        exact = sorted(set(exact_links[req_id]))
        keyword_candidates = set(inferred_links[req_id]) - set(exact)
        model_ids = {item["case_id"] for item in model_candidates[req_id]} - set(exact)
        inferred = sorted(keyword_candidates | model_ids)
        rows.append(
            {
                "requirement_id": req_id,
                "exact_case_ids": exact,
                "inferred_candidate_case_ids": inferred,
                "model_links": sorted(model_candidates[req_id], key=lambda item: item["case_id"]),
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
        "gap_requirement_ids": [row["requirement_id"] for row in rows if row["status"] == "gap"],
        "inferred_only_requirement_ids": [row["requirement_id"] for row in rows if row["status"] == "inferred_only"],
        "orphan_case_ids": sorted(set(all_case_ids) - case_ids_with_exact),
        "unknown_requirement_refs": unknown_refs,
        "rejected_model_links": rejected_model_links,
    }


def rtm_to_csv(report: dict[str, Any]) -> str:
    """One row per requirement. Exact and inferred links are separate columns."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["requirement_id", "status", "covered", "exact_case_ids", "inferred_candidate_case_ids"])
    for row in report["requirements"]:
        writer.writerow(
            [
                row["requirement_id"],
                row["status"],
                str(row["covered"]).lower(),
                ";".join(row["exact_case_ids"]),
                ";".join(row["inferred_candidate_case_ids"]),
            ]
        )
    return buffer.getvalue()
