"""Group JSON failure records by normalized error signature."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from qa_pipeline.triage import group_failures


def _load_events(path: Path) -> list[dict[str, Any]]:
    raw = path.read_text(encoding="utf-8")
    try:
        value = json.loads(raw)
        if isinstance(value, dict):
            value = [value]
        if isinstance(value, list) and all(isinstance(item, dict) for item in value):
            return value
    except json.JSONDecodeError:
        pass
    events = []
    for line_number, line in enumerate(raw.splitlines(), start=1):
        if line.strip():
            event = json.loads(line)
            if not isinstance(event, dict):
                raise ValueError(f"line {line_number} must be a JSON object")
            events.append(event)
    return events


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        groups = group_failures(_load_events(args.input))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2
    serialized = json.dumps({"groups": groups}, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
