"""Generate logs/cost.json from normalized JSONL token-usage events."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from qa_pipeline.costs import summarize_usage


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    events = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON on line {line_number}: {exc.msg}") from exc
        if not isinstance(event, dict):
            raise ValueError(f"line {line_number} must contain a JSON object")
        events.append(event)
    return events


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path, help="normalized JSONL usage events")
    parser.add_argument("--prices", type=Path, help="optional model prices JSON")
    parser.add_argument("--output", type=Path, default=Path("logs/cost.json"))
    parser.add_argument("--opus-model", default="opus")
    args = parser.parse_args()

    try:
        events = _read_jsonl(args.events)
        prices = json.loads(args.prices.read_text(encoding="utf-8")) if args.prices else {}
        report = summarize_usage(events, prices, opus_model=args.opus_model)
        report["source"] = str(args.events)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2

    print(json.dumps({"ok": True, "output": str(args.output), **report}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
