"""UC-01: build requirement-review.json from a requirement file and optional model judgments."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.requirement_review import build_review


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--requirements", type=Path, required=True, help="requirement text file, one requirement per line")
    parser.add_argument("--source", choices=["jira-mcp", "jira-rest", "manual-text"], default="manual-text")
    parser.add_argument("--judgments", type=Path, help="JSON object keyed by requirement_id from the analyst subagent")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    text = args.requirements.read_text(encoding="utf-8")
    judgments = json.loads(args.judgments.read_text(encoding="utf-8")) if args.judgments else None
    source_id = args.requirements.as_posix()
    report = build_review(args.ticket, args.source, source_id, text, judgments)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": args.output.as_posix(), **report["summary"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
