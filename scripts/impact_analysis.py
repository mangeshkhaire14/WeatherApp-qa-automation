"""UC-04: change impact from a git diff and a component map. Read-only: runs git diff only."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.impact import analyze, changed_files_from_git, parse_component_map


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--repo", type=Path, required=True, help="SUT repository (read only)")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--component-map", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        changed = changed_files_from_git(args.repo, args.base, args.head)
    except Exception as exc:  # git missing, bad ref, or not a repository: report, do not guess
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2

    report = analyze(
        args.ticket,
        f"{args.base}..{args.head}",
        changed,
        parse_component_map(args.component_map.read_text(encoding="utf-8")),
        args.component_map.as_posix(),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "output": args.output.as_posix(), **report["summary"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
