"""Phase 2 gate: the Phase 3 review must be valid, not reject, and bound to the current cases file."""

import json

from qa_pipeline.phase2_gate import validate_review

SHA = "a" * 64


def _write_review(folder, **overrides):
    review = {
        "ticket_id": "T-1",
        "status": "approve",
        "iteration": 1,
        "findings": [],
        "cases_sha256": SHA,
    }
    review.update(overrides)
    path = folder / "ph03-test-case-reviewer" / "review.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(review), encoding="utf-8")


def test_missing_review_fails(tmp_path):
    result = validate_review(tmp_path, SHA)
    assert not result["valid"]
    assert result["errors"] == ["file missing"]


def test_current_approved_review_passes(tmp_path):
    _write_review(tmp_path)
    assert validate_review(tmp_path, SHA)["valid"]


def test_reject_status_fails(tmp_path):
    _write_review(tmp_path, status="reject")
    result = validate_review(tmp_path, SHA)
    assert not result["valid"]
    assert any("reject" in error for error in result["errors"])


def test_stale_review_fails(tmp_path):
    _write_review(tmp_path)
    result = validate_review(tmp_path, "b" * 64)
    assert not result["valid"]
    assert any("stale" in error for error in result["errors"])


def test_review_without_hash_fails(tmp_path):
    path = tmp_path / "ph03-test-case-reviewer"
    path.mkdir(parents=True)
    (path / "review.json").write_text(
        json.dumps({"ticket_id": "T-1", "status": "approve", "iteration": 1, "findings": []}),
        encoding="utf-8",
    )
    result = validate_review(tmp_path, SHA)
    assert not result["valid"]
    assert any("cases_sha256" in error for error in result["errors"])
