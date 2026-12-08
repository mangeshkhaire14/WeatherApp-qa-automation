"""Phase 5 review: references must be known case IDs or manifest files; the verdict follows the template rules."""

from qa_pipeline.test_review import check_references, verdict


def test_manifest_references_are_known():
    findings = [{"severity": "low", "finding": "x", "source_refs": ["T-1-TC-001", "tests/generated/a.py"]}]
    assert check_references(findings, {"T-1-TC-001"}, {"tests/generated/a.py"}) == []


def test_unknown_manifest_reference_is_rejected():
    findings = [{"severity": "low", "finding": "x", "source_refs": ["tests/generated/missing.py"]}]
    assert check_references(findings, {"T-1-TC-001"}, {"tests/generated/a.py"})


def test_high_finding_rejects_before_cap_and_is_capped_at_three():
    findings = [{"severity": "high", "finding": "x", "source_refs": ["T-1-TC-001"]}]
    assert verdict(findings, 2)[0] == "reject"
    assert verdict(findings, 3)[0] == "approve_with_concerns"
