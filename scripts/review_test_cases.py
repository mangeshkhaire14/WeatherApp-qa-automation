"""Compute the Phase 3 verdict for test cases from a reviewer's findings.

Exit 0 when the review is written and its references are valid.

Usage:
  py -m scripts.review_test_cases --ticket <TICKET> --cases <ph2_test_cases.json> \
      --review <requirement-review.json> --findings <findings.json> --iteration <n> \
      --output <review.json>

findings.json: a JSON array of {"severity", "finding", "source_refs"} written by the reviewer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from qa_pipeline.test_review import check_references, verdict


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--findings", type=Path, required=True)
    parser.add_argument("--iteration", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    review = json.loads(args.review.read_text(encoding="utf-8"))
    findings = json.loads(args.findings.read_text(encoding="utf-8"))

    case_ids = {case["id"] for case in cases["cases"]}
    requirement_ids = {item["requirement_id"] for item in review["requirements"]}
    errors = check_references(findings, case_ids, requirement_ids)
    if errors:
        print(json.dumps({"valid": False, "errors": errors}, indent=2))
        return 1

    status, cap = verdict(findings, args.iteration)
    digest = hashlib.sha256(args.cases.read_bytes()).hexdigest()
    document = {
        "ticket_id": args.ticket,
        "status": status,
        "iteration": args.iteration,
        "cases_sha256": digest,
        "findings": findings,
    }
    if cap:
        document["cap_applied"] = cap
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"valid": True, "status": status, "cap_applied": cap, "output": str(args.output)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
