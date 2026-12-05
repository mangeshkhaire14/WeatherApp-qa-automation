"""Score UC-02 ticket classification, risk level, low-confidence routing, and tricky-ticket accuracy."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from qa_pipeline.classification import build_classification

ROOT = Path(__file__).resolve().parents[2]


def score_cases(
    golden: list[dict[str, Any]],
    predictions: list[dict[str, Any]],
    *,
    confidence_threshold: float = 0.6,
) -> dict[str, Any]:
    prediction_by_id = {item["case_id"]: item for item in predictions}
    correct = 0
    risk_correct = 0
    risk_total = 0
    tricky_total = 0
    tricky_correct = 0
    low_confidence = 0
    correctly_routed = 0
    missing_predictions = []

    for case in golden:
        prediction = prediction_by_id.get(case["case_id"])
        if prediction is None:
            missing_predictions.append(case["case_id"])
            continue
        label_matches = prediction.get("classification") == case["expected_classification"]
        correct += int(label_matches)
        if "expected_risk" in case:
            risk_total += 1
            risk_matches = prediction.get("risk_level") == case["expected_risk"]
            risk_correct += int(risk_matches)
            if case.get("tricky"):
                tricky_total += 1
                tricky_correct += int(label_matches and risk_matches)
        confidence = prediction.get("confidence", 0)
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
            confidence = 0
        should_route = confidence < confidence_threshold
        if should_route:
            low_confidence += 1
            correctly_routed += int(prediction.get("route_to_human") is True)

    count = len(golden)
    return {
        "cases": count,
        "classification_accuracy": round(correct / count, 4) if count else 0.0,
        "risk_accuracy": round(risk_correct / risk_total, 4) if risk_total else None,
        "tricky_case_accuracy": round(tricky_correct / tricky_total, 4) if tricky_total else None,
        "confidence_threshold": confidence_threshold,
        "low_confidence_cases": low_confidence,
        "low_confidence_routed": correctly_routed,
        "low_confidence_routing_rate": round(correctly_routed / low_confidence, 4) if low_confidence else 1.0,
        "missing_predictions": missing_predictions,
    }


def judgments_to_predictions(golden: list[dict[str, Any]], judgments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Run the deterministic pipeline on each subagent judgment, so risk comes from the matrix, not the model."""
    judgment_by_id = {item["case_id"]: item for item in judgments}
    predictions = []
    for case in golden:
        judgment = judgment_by_id.get(case["case_id"], {})
        report = build_classification(case["case_id"], case["ticket_text"], judgment)
        predictions.append(
            {
                "case_id": case["case_id"],
                "classification": judgment.get("change_type"),
                "risk_level": report["risk_level"],
                "confidence": report["confidence"],
                "route_to_human": report["route_to_human"],
            }
        )
    return predictions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--judgments", type=Path, required=True, help="JSON array from the classifier subagent")
    parser.add_argument("--golden", type=Path, default=Path(__file__).with_name("golden.json"))
    parser.add_argument("--confidence-threshold", type=float, default=0.6)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    golden = json.loads(args.golden.read_text(encoding="utf-8"))
    judgments = json.loads(args.judgments.read_text(encoding="utf-8"))
    predictions = judgments_to_predictions(golden, judgments)
    report = score_cases(golden, predictions, confidence_threshold=args.confidence_threshold)
    serialized = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
