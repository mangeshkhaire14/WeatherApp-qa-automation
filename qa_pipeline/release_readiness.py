"""Calculate release readiness only from supplied, machine-generated metrics."""

from __future__ import annotations

from typing import Any


def calculate_readiness(
    metrics: dict[str, Any],
    *,
    minimum_coverage: float = 85.0,
    minimum_classification_accuracy: float = 0.85,
    minimum_ambiguity_accuracy: float = 0.8,
) -> dict[str, Any]:
    checks = {
        "tests_pass": metrics.get("tests_total", 0) > 0 and metrics.get("tests_failed", 0) == 0,
        "coverage": metrics.get("coverage_percent", 0) >= minimum_coverage,
        "classification_accuracy": metrics.get("classification_accuracy", 0) >= minimum_classification_accuracy,
        "ambiguity_accuracy": metrics.get("ambiguity_accuracy", 0) >= minimum_ambiguity_accuracy,
        "schema_validation": metrics.get("schema_failures", 0) == 0,
        "security_scan": metrics.get("security_findings", 0) == 0,
    }
    passed = sum(checks.values())
    return {
        "decision": "READY" if all(checks.values()) else "NOT_READY",
        "checks": checks,
        "passed_checks": passed,
        "total_checks": len(checks),
        "readiness_percent": round(passed / len(checks) * 100, 2),
        "source": "supplied metrics; no model-generated values",
    }
