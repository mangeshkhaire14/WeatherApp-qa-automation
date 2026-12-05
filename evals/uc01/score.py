"""Score UC-01 ambiguity predictions and deterministic vague-word counts."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

VAGUE_TERMS = (
    "as soon as possible",
    "easy to use",
    "normal usage",
    "quickly",
    "reliable",
    "intuitive",
    "relevant",
    "reasonable time",
    "fast",
    "easy",
    "robust",
    "appropriate",
)
ROOT = Path(__file__).resolve().parents[2]


def find_vague_terms(text: str) -> list[str]:
    found = []
    for term in VAGUE_TERMS:
        pattern = rf"(?<!\w){re.escape(term)}(?!\w)"
        if re.search(pattern, text, flags=re.IGNORECASE):
            found.append(term)
    return found


def _f1(expected: set[str], actual: set[str]) -> float:
    if not expected and not actual:
        return 1.0
    if not expected or not actual:
        return 0.0
    precision = len(expected & actual) / len(actual)
    recall = len(expected & actual) / len(expected)
    return round(2 * precision * recall / (precision + recall), 4) if precision + recall else 0.0


def score_cases(golden: list[dict[str, Any]], predictions: list[dict[str, Any]]) -> dict[str, Any]:
    prediction_by_id = {item["case_id"]: item for item in predictions}
    model_scores = []
    rule_scores = []
    decision_correct = 0
    missed_predictions = []
    total_rule_vague_words = 0

    for case in golden:
        prediction = prediction_by_id.get(case["case_id"], {})
        expected = set(case["expected_vague_terms"])
        model_terms = {str(term).lower() for term in prediction.get("vague_terms", [])}
        rule_terms = set(find_vague_terms(case["story"]))
        model_scores.append(_f1(expected, model_terms))
        rule_scores.append(_f1(expected, rule_terms))
        total_rule_vague_words += len(rule_terms)
        if prediction.get("decisions_needed") is case["decisions_needed"]:
            decision_correct += 1
        else:
            missed_predictions.append(case["case_id"])

    count = len(golden)
    return {
        "cases": count,
        "model_vague_term_f1": round(sum(model_scores) / count, 4) if count else 0.0,
        "rule_based_vague_term_f1": round(sum(rule_scores) / count, 4) if count else 0.0,
        "rule_based_vague_word_count": total_rule_vague_words,
        "decisions_needed_accuracy": round(decision_correct / count, 4) if count else 0.0,
        "decision_mismatches": missed_predictions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--golden", type=Path, default=Path(__file__).with_name("golden.json"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    report = score_cases(
        json.loads(args.golden.read_text(encoding="utf-8")),
        json.loads(args.predictions.read_text(encoding="utf-8")),
    )
    serialized = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def judgments_to_predictions(golden: list[dict[str, Any]], judgments: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Run the deterministic review on each subagent judgment, so grounding and merging are the real pipeline."""
    from qa_pipeline.requirement_review import build_review

    predictions = []
    for case in golden:
        text = f"{case['case_id']}: {case['story']}"
        review = build_review(case["case_id"], "manual-text", "blind-golden", text,
                              {case["case_id"]: judgments.get(case["case_id"], {})} if judgments else None)
        entry = review["requirements"][0]
        predictions.append(
            {
                "case_id": case["case_id"],
                "vague_terms": [p["phrase"] for p in entry["model"]["ambiguous_phrases"]] + entry["rule_based"]["vague_terms"],
                "decisions_needed": entry["decisions_needed"],
                "testability_score": entry["model"]["testability_score"],
            }
        )
    return predictions
