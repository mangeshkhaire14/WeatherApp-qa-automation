"""Validate a JSON artifact against its capstone schema."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.schema_validation import validate_instance

SCHEMA_NAMES = {
    "ph0",
    "ph2",
    "review",
    "defect",
    "impact",
    "requirement-review",
    "classification",
    "knowledge-answer",
    "impact-analysis",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path, help="JSON artifact to validate")
    parser.add_argument("--schema", choices=sorted(SCHEMA_NAMES), required=True)
    args = parser.parse_args()

    schema_path = Path(__file__).resolve().parents[1] / "schemas" / f"{args.schema}.schema.json"
    try:
        artifact = json.loads(args.artifact.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}, indent=2))
        return 2

    errors = validate_instance(artifact, schema)
    print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
