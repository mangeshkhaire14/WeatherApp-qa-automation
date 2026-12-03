import json
from pathlib import Path

from qa_pipeline.schema_validation import validate_instance

ROOT = Path(__file__).resolve().parents[1]


def load_schema(name: str) -> dict:
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def test_valid_ph0_artifact_passes_schema():
    artifact = {
        "ticket_id": "SCRUM-101",
        "classification": "feature",
        "confidence": 0.9,
        "findings": [{"finding": "Acceptance criteria are measurable", "source_refs": ["AC-1"]}],
        "decisions_needed": [],
    }

    assert validate_instance(artifact, load_schema("ph0.schema.json")) == []


def test_finding_without_source_reference_is_rejected():
    artifact = {
        "ticket_id": "SCRUM-101",
        "classification": "feature",
        "confidence": 0.9,
        "findings": [{"finding": "Unsupported claim", "source_refs": []}],
        "decisions_needed": [],
    }

    errors = validate_instance(artifact, load_schema("ph0.schema.json"))

    assert any("at least 1 item" in error for error in errors)


def test_unsupported_schema_keyword_fails_loudly():
    errors = validate_instance("value", {"type": "string", "format": "date"})

    assert errors == ["$: unsupported schema keyword(s): format"]
