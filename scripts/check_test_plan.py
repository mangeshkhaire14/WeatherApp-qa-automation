"""UC-05: check a generated test plan for sections, story IDs, and unsourced numbers or dates.

Exit 0 only when the plan is complete. Pass every source document with --source so that
numbers and dates in the plan can be traced back to the story.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.test_plan import plan_checks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="test plan Markdown file")
    parser.add_argument("--source", action="append", default=[], type=Path, help="source document (repeatable)")
    args = parser.parse_args()

    sources = {path.name: path.read_text(encoding="utf-8", errors="replace") for path in args.source}
    report = plan_checks(args.plan.read_text(encoding="utf-8"), sources)
    print(json.dumps(report, indent=2))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
