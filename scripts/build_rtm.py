"""Build an RTM; inferred keyword links never count as requirement coverage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from qa_pipeline.rtm import build_rtm


def _load_array(path: Path) -> list[dict[str, Any]]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ValueError(f"{path} must contain a JSON array of objects")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("docs/artifacts/rtm.json"))
    parser.add_argument("--inference-threshold", type=float, default=0.25)
    args = parser.parse_args()

    try:
        report = build_rtm(
            _load_array(args.requirements),
            _load_array(args.cases),
            inference_threshold=args.inference_threshold,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError, KeyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2
    print(json.dumps({"ok": True, **report}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
