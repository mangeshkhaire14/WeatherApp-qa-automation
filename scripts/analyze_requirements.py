"""Count vague terms in one requirement without inventing missing decisions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.requirement_quality import analyze_requirement


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="plain-text requirement story")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    report = analyze_requirement(args.input.read_text(encoding="utf-8"))
    serialized = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
