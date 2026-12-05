"""Score UC-06 gap and orphan detection on the planted RTM set.

A requirement is uncovered unless it has an exact ID link. Keyword or model-proposed candidates
never count as coverage, so they cannot hide a gap. Passing the model's proposed links with
--model-links tests whether they create false coverage.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from qa_pipeline.rtm import build_rtm

GOLDEN = Path(__file__).with_name("golden.json")


def score_rtm(golden: dict[str, Any], model_links: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    report = build_rtm(golden["requirements"], golden["cases"], model_links=model_links)
    covered_by_row = {row["requirement_id"]: row["covered"] for row in report["requirements"]}

    gaps_found = [req for req in golden["expected_gap_ids"] if not covered_by_row.get(req, False)]
    orphans_found = [case for case in golden["expected_orphan_ids"] if case in report["orphan_case_ids"]]
    false_coverage = [
        req for req, covered in covered_by_row.items() if covered and req not in golden["expected_covered_ids"]
    ]
    expected_total = len(golden["expected_gap_ids"]) + len(golden["expected_orphan_ids"])
    found_total = len(gaps_found) + len(orphans_found)

    return {
        "expected_findings": expected_total,
        "found_findings": found_total,
        "gaps_found": gaps_found,
        "orphans_found": orphans_found,
        "false_coverage_ids": false_coverage,
        "inferred_only_ids": report["inferred_only_requirement_ids"],
        "rejected_model_links": report["rejected_model_links"],
        "all_planted_found": found_total == expected_total and not false_coverage,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--golden", type=Path, default=GOLDEN)
    parser.add_argument("--model-links", type=Path, help="JSON array of model-proposed links")
    args = parser.parse_args()

    links = json.loads(args.model_links.read_text(encoding="utf-8")) if args.model_links else None
    report = score_rtm(json.loads(args.golden.read_text(encoding="utf-8")), links)
    print(json.dumps(report, indent=2))
    return 0 if report["all_planted_found"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
