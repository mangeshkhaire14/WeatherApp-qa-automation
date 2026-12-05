"""Phase 0 + Phase 1 gate: validate every output for one ticket and report pass or fail.

Required outputs: ph0_classification.json, requirement-review.json, classification.json,
ph1_test_plan.md. Optional when present: impact-analysis.json. The plan is checked against
every source document under inputs/ and against the Phase 0 artifact, so an unsourced number
or date in the plan fails the gate.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from qa_pipeline.schema_validation import validate_instance
from qa_pipeline.test_plan import plan_checks

SCHEMAS_DIR = Path(__file__).resolve().parents[1] / "schemas"
REQUIRED_JSON = {
    "ph0_classification.json": "ph0",
    "requirement-review.json": "requirement-review",
    "classification.json": "classification",
}
OPTIONAL_JSON = {"impact-analysis.json": "impact-analysis"}
PLAN_FILE = "ph1_test_plan.md"


def _schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMAS_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


def _check_json(path: Path, schema_name: str) -> dict[str, Any]:
    if not path.is_file():
        return {"present": False, "valid": False, "errors": ["file missing"]}
    try:
        instance = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"present": True, "valid": False, "errors": [f"invalid JSON: {exc}"]}
    errors = validate_instance(instance, _schema(schema_name))
    return {"present": True, "valid": not errors, "errors": errors}


def validate_ticket(artifact_root: Path, ticket: str) -> dict[str, Any]:
    folder = artifact_root / ticket
    results: dict[str, Any] = {}
    all_ok = True

    for filename, schema_name in REQUIRED_JSON.items():
        results[filename] = _check_json(folder / filename, schema_name)
        all_ok = all_ok and results[filename]["valid"]

    for filename, schema_name in OPTIONAL_JSON.items():
        if (folder / filename).is_file():
            results[filename] = _check_json(folder / filename, schema_name)
            all_ok = all_ok and results[filename]["valid"]

    plan_path = folder / PLAN_FILE
    if plan_path.is_file():
        sources = {
            path.name: path.read_text(encoding="utf-8", errors="replace")
            for path in sorted((folder / "inputs").glob("*")) if path.is_file()
        }
        ph0 = folder / "ph0_classification.json"
        if ph0.is_file():
            sources["ph0_classification.json"] = ph0.read_text(encoding="utf-8")
        plan = plan_checks(plan_path.read_text(encoding="utf-8"), sources)
        results[PLAN_FILE] = {"present": True, "valid": plan["complete"], "errors": [], "checks": plan}
        all_ok = all_ok and plan["complete"]
    else:
        results[PLAN_FILE] = {"present": False, "valid": False, "errors": ["file missing"]}
        all_ok = False

    return {"ticket": ticket, "passed": all_ok, "results": results}
