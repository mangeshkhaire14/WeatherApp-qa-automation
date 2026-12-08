"""Phase 3 verdict rules: template thresholds, iteration cap, and reference checks."""

from qa_pipeline.test_review import check_references, verdict


def f(severity, ref="AC2"):
    return {"severity": severity, "finding": "x", "source_refs": [ref]}


def test_no_findings_approves():
    assert verdict([], 1) == ("approve", "")


def test_one_or_two_concerns_approve_with_concerns():
    assert verdict([f("medium")], 1)[0] == "approve_with_concerns"
    assert verdict([f("medium"), f("low")], 1)[0] == "approve_with_concerns"


def test_three_concerns_reject():
    assert verdict([f("medium"), f("low"), f("medium")], 1)[0] == "reject"


def test_any_high_or_critical_rejects():
    assert verdict([f("high")], 1)[0] == "reject"
    assert verdict([f("critical"), f("low")], 1)[0] == "reject"


def test_info_alone_does_not_change_verdict():
    assert verdict([f("info")], 1)[0] == "approve"


def test_iteration_cap_turns_reject_into_approve_with_concerns():
    status, cap = verdict([f("high")], 3)
    assert status == "approve_with_concerns"
    assert "iteration cap" in cap


def test_iteration_cap_does_not_apply_before_three():
    status, cap = verdict([f("high")], 2)
    assert status == "reject"
    assert cap == ""


def test_unknown_reference_is_rejected():
    errors = check_references([f("low", "EPMCDMETST-60427-TC-099")], {"EPMCDMETST-60427-TC-001"}, {"AC2"})
    assert errors and "unknown reference" in errors[0]


def test_known_references_pass():
    assert check_references([f("low", "EPMCDMETST-60427-TC-001")], {"EPMCDMETST-60427-TC-001"}, {"AC2"}) == []
    assert check_references([f("low", "AC2")], set(), {"AC2"}) == []
