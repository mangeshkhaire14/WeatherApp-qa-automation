"""Check Phase 2 test cases against the Phase 1 requirement review. Exit 0 when valid.

Usage:
  py -m scripts.check_test_cases --ticket <TICKET> --cases <ph2_test_cases.json> \
      --review <requirement-review.json> --source <file> [--source <file> ...] \
      [--not-testable-demo <requirement-id> ...]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.test_cases import check_cases


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--source", type=Path, action="append", required=True)
    parser.add_argument("--not-testable-demo", action="append", default=[])
    args = parser.parse_args()

    doc = json.loads(args.cases.read_text(encoding="utf-8"))
    review = json.loads(args.review.read_text(encoding="utf-8"))
    requirement_ids = [item["requirement_id"] for item in review["requirements"]]
    sources_text = "\n".join(path.read_text(encoding="utf-8") for path in args.source)
    result = check_cases(doc, args.ticket, requirement_ids, set(args.not_testable_demo), sources_text)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
