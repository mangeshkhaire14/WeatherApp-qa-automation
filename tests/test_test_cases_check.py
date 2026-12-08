"""Phase 2 test-case checks: IDs, coverage, demo-mode status, numbering, taxonomy, sourced numbers."""

from qa_pipeline.test_cases import check_cases

TICKET = "EPMCDMETST-60427"
STORY = "The forecast section loads within 2 seconds. Forecast is cached for 5 minutes."


def case(
    cid="EPMCDMETST-60427-TC-001",
    traces=("AC2",),
    status="planned",
    steps=None,
    title="Show five days",
    expected="Five day cards are shown",
    tags=("functional",),
):
    return {
        "id": cid,
        "title": title,
        "preconditions": ["Demo mode"],
        "steps": steps or [{"n": 1, "action": "Search for London", "data": "London"}],
        "expected": expected,
        "priority": "P0",
        "tags": list(tags),
        "traceability": list(traces),
        "reuse_decision": "new",
        "status": status,
    }


def run(cases, requirements=("AC1", "AC2"), untestable=(), decisions=(), sources=STORY):
    doc = {"ticket": TICKET, "generated_at": "2026-12-06", "cases": cases, "decisions_needed": list(decisions)}
    return check_cases(doc, TICKET, list(requirements), set(untestable), sources)


def test_valid_case_covering_all_requirements_passes():
    cases = [case(traces=("AC1",), cid="EPMCDMETST-60427-TC-001"), case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002")]
    result = run(cases)
    assert result["valid"], result["errors"]


def test_bad_id_format_is_rejected():
    result = run([case(cid="TC-1", traces=("AC1",)), case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002")])
    assert any("id must match" in e for e in result["errors"])


def test_uncovered_requirement_is_rejected_unless_decided():
    result = run([case(traces=("AC1",))])
    assert "AC2" in result["uncovered_requirements"]
    result = run([case(traces=("AC1",))], decisions=["AC2: endpoint shape open"])
    assert "AC2" not in result["uncovered_requirements"]


def test_demo_untestable_requirement_needs_not_tested_status():
    cases = [
        case(traces=("AC1",), cid="EPMCDMETST-60427-TC-001"),
        case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002", status="planned"),
    ]
    result = run(cases, untestable=("AC2",))
    assert any("not 'not_tested_demo_mode'" in e for e in result["errors"])


def test_not_tested_status_on_testable_requirement_is_rejected():
    cases = [
        case(traces=("AC1",), cid="EPMCDMETST-60427-TC-001", status="not_tested_demo_mode"),
        case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002"),
    ]
    result = run(cases)
    assert any("traces to no demo-untestable" in e for e in result["errors"])


def test_steps_must_be_numbered_in_order():
    steps = [{"n": 1, "action": "A", "data": ""}, {"n": 3, "action": "B", "data": ""}]
    result = run([case(traces=("AC1",), steps=steps), case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002")])
    assert any("numbered 1..n" in e for e in result["errors"])


def test_reuse_must_be_new_and_tag_in_taxonomy():
    bad = case(traces=("AC1",), tags=("random",))
    bad["reuse_decision"] = "extend:old-1"
    result = run([bad, case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002")])
    assert any("reuse_decision" in e for e in result["errors"])
    assert any("taxonomy" in e for e in result["errors"])


def test_unit_number_must_appear_in_sources():
    cases = [case(traces=("AC1",), expected="Loads within 3 seconds"), case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002")]
    result = run(cases)
    assert any("'3 seconds' is not in the sources" in e for e in result["errors"])


def test_sourced_unit_number_passes():
    cases = [case(traces=("AC1",), expected="Loads within 2 seconds"), case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002")]
    result = run(cases)
    assert result["valid"], result["errors"]


def test_unknown_traceability_is_rejected():
    result = run([case(traces=("AC99",)), case(traces=("AC2",), cid="EPMCDMETST-60427-TC-002")])
    assert any("AC99" in e and "not in the review" in e for e in result["errors"])
