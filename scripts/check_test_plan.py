"""Fail when a generated test plan omits required sections."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.requirement_quality import missing_test_plan_sections


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="test plan Markdown file")
    args = parser.parse_args()

    missing = missing_test_plan_sections(args.plan.read_text(encoding="utf-8"))
    print(json.dumps({"complete": not missing, "missing_sections": missing}, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
