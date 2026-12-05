"""UC-02: build classification.json from a ticket text file and the classifier subagent's judgment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.classification import build_classification


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--text-file", type=Path, required=True)
    parser.add_argument("--judgment", type=Path, required=True, help="JSON from the classifier subagent")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    text = args.text_file.read_text(encoding="utf-8")
    judgment = json.loads(args.judgment.read_text(encoding="utf-8"))
    report = build_classification(args.ticket, text, judgment)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
