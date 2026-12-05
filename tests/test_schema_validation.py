import json
from pathlib import Path

from qa_pipeline.schema_validation import validate_instance

ROOT = Path(__file__).resolve().parents[1]


def load_schema(name: str) -> dict:
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def ph0_sample(**overrides) -> dict:
    artifact = {
        "ticket": "SCRUM-101",
        "ticket_type": "Story",
        "confidence": "high",
        "rationale": "issuetype=Story; no hotfix labels",
        "phase_set": ["classification", "test-plan"],
        "epic_children": [],
        "source": "manual-text",
        "summary": "Multi-day forecast",
        "description": "5-day forecast below current weather",
        "findings": [{"finding": "Acceptance criteria are measurable", "source_refs": ["AC-1"]}],
        "decisions_needed": [],
    }
    artifact.update(overrides)
    return artifact


def test_valid_ph0_artifact_passes_schema():
    assert validate_instance(ph0_sample(), load_schema("ph0.schema.json")) == []


def test_finding_without_source_reference_is_rejected():
    artifact = ph0_sample(findings=[{"finding": "Unsupported claim", "source_refs": []}])

    errors = validate_instance(artifact, load_schema("ph0.schema.json"))

    assert any("at least 1 item" in error for error in errors)


def test_ph0_ticket_type_outside_template_enum_is_rejected():
    errors = validate_instance(ph0_sample(ticket_type="feature"), load_schema("ph0.schema.json"))

    assert any("not one of" in error for error in errors)


def test_unsupported_schema_keyword_fails_loudly():
    errors = validate_instance("value", {"type": "string", "format": "date"})

    assert errors == ["$: unsupported schema keyword(s): format"]
