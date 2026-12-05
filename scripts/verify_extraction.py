"""Check that every extracted requirement line appears verbatim in the source story. Exit 1 if any does not."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.grounding import lines_missing_from_source


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extracted", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()

    missing = lines_missing_from_source(
        args.extracted.read_text(encoding="utf-8"),
        args.source.read_text(encoding="utf-8"),
    )
    print(json.dumps({"verbatim": not missing, "missing_lines": missing}, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
