"""Write inputs/requirements.txt from a story file, then verify every line is verbatim in the story.

Usage: py -m scripts.extract_requirements --source <story.md> --output <requirements.txt>
Exit 0 when the output was written and every line is verbatim. Exit 1 when any line is not.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.extract_requirements import extract
from qa_pipeline.grounding import lines_missing_from_source


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    source_text = args.source.read_text(encoding="utf-8")
    lines = extract(source_text)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    missing = lines_missing_from_source("\n".join(lines), source_text)
    print(json.dumps({"count": len(lines), "verbatim": not missing, "missing_lines": missing}, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
