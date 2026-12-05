"""UC-02: ticket change-type and risk-based test scoping.

The model proposes a closed change type, impact, likelihood, and evidence. The risk
level is computed here from a fixed matrix, so the same inputs always give the same
risk. Sensitive-area keywords raise impact to at least high. Low confidence or any
invalid label routes the ticket to a human instead of guessing.
"""

from __future__ import annotations

import re
from typing import Any

from qa_pipeline.grounding import check_findings

CHANGE_TYPES = ("feature", "defect_fix", "config_change", "refactor", "integration")
LEVELS = ("low", "medium", "high")
LEVEL_WEIGHT = {"low": 1, "medium": 2, "high": 3}
CONFIDENCE_THRESHOLD = 0.6

SENSITIVE_PATTERNS = (
    r"\bpayment", r"\bbilling\b", r"\bauth", r"\bpassword", r"\bcredential", r"\bsecret",
    r"\btoken", r"\bpersonal data\b", r"\bpii\b", r"\bsession\b", r"\bpermission", r"\bcard number",
)

TEST_TYPES_BY_CHANGE = {
    "feature": ["functional", "api_contract", "ui_e2e"],
    "defect_fix": ["targeted_regression", "api_contract"],
    "config_change": ["smoke", "configuration_check"],
    "refactor": ["regression_slice", "api_contract"],
    "integration": ["integration", "contract", "error_handling"],
}
EXTRA_TEST_TYPES_BY_RISK = {
    "medium": ["negative_paths"],
    "high": ["negative_paths", "security_checks", "performance_smoke"],
}


def is_sensitive(text: str) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in SENSITIVE_PATTERNS)


def risk_level(impact: str, likelihood: str, sensitive: bool) -> str:
    """Impact x likelihood matrix. Sensitive areas force impact to at least high."""
    effective_impact = "high" if sensitive else impact
    score = LEVEL_WEIGHT[effective_impact] * LEVEL_WEIGHT[likelihood]
    if score >= 6:
        return "high"
    if score >= 3:
        return "medium"
    return "low"


def recommended_test_types(change_type: str, risk: str) -> list[str]:
    types = list(TEST_TYPES_BY_CHANGE[change_type])
    for extra in EXTRA_TEST_TYPES_BY_RISK.get(risk, []):
        if extra not in types:
            types.append(extra)
    return types


def build_classification(ticket: str, text: str, judgment: dict[str, Any]) -> dict[str, Any]:
    reasons: list[str] = []
    change_type = judgment.get("change_type", "")
    impact = judgment.get("impact", "")
    likelihood = judgment.get("likelihood", "")
    confidence = judgment.get("confidence", 0.0)

    if change_type not in CHANGE_TYPES:
        reasons.append(f"invalid change_type {change_type!r}")
    if impact not in LEVELS:
        reasons.append(f"invalid impact {impact!r}")
    if likelihood not in LEVELS:
        reasons.append(f"invalid likelihood {likelihood!r}")
    if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0 <= confidence <= 1:
        confidence = 0.0
        reasons.append("invalid confidence")

    raw_evidence = judgment.get("evidence", [])
    claimless = [{**item, "reason": "missing claim"} for item in raw_evidence if not str(item.get("claim", "")).strip()]
    grounded_input = [item for item in raw_evidence if str(item.get("claim", "")).strip()]
    evidence, rejected = check_findings(grounded_input, text, quote_key="quote")
    rejected = rejected + claimless
    if not evidence:
        reasons.append("no grounded evidence quote")

    sensitive = is_sensitive(text)
    if reasons:
        level = "high" if sensitive else "medium"
        types = ["manual_review"]
        route = True
    else:
        level = risk_level(impact, likelihood, sensitive)
        types = recommended_test_types(change_type, level)
        route = confidence < CONFIDENCE_THRESHOLD
        if route:
            reasons.append(f"confidence {confidence} below {CONFIDENCE_THRESHOLD}")

    return {
        "ticket": ticket,
        "change_type": change_type if change_type in CHANGE_TYPES else "feature",
        "impact": impact if impact in LEVELS else "high",
        "likelihood": likelihood if likelihood in LEVELS else "high",
        "risk_level": level,
        "sensitive_area": sensitive,
        "affected_modules": [str(item) for item in judgment.get("affected_modules", []) if str(item).strip()],
        "recommended_test_types": types,
        "confidence": float(confidence),
        "route_to_human": route,
        "route_reasons": reasons,
        "evidence": [{"claim": str(item.get("claim", "")), "quote": item["quote"]} for item in evidence],
        "rejected_evidence": [{"claim": item.get("claim", ""), "reason": item["reason"]} for item in rejected],
    }
