from evals.uc01.score import score_cases as score_uc01
from evals.uc02.score import score_cases as score_uc02
from qa_pipeline.readiness import make_readiness_report
from qa_pipeline.release_readiness import calculate_readiness
from qa_pipeline.requirement_quality import analyze_requirement, missing_test_plan_sections
from qa_pipeline.rtm import build_rtm
from qa_pipeline.triage import group_failures, normalize_error_signature
from scripts.readiness_preflight import _get_status


def test_uc01_score_compares_model_and_rule_based_results():
    golden = [{"case_id": "1", "story": "Load quickly", "expected_vague_terms": ["quickly"], "decisions_needed": True}]
    predictions = [{"case_id": "1", "vague_terms": ["quickly"], "decisions_needed": True}]

    report = score_uc01(golden, predictions)

    assert report["model_vague_term_f1"] == 1.0
    assert report["rule_based_vague_term_f1"] == 1.0
    assert report["rule_based_vague_word_count"] == 1


def test_uc02_score_reports_accuracy_and_low_confidence_routing():
    golden = [
        {"case_id": "1", "expected_classification": "bug"},
        {"case_id": "2", "expected_classification": "feature"},
    ]
    predictions = [
        {"case_id": "1", "classification": "bug", "confidence": 0.9},
        {"case_id": "2", "classification": "unknown", "confidence": 0.3, "route_to_human": True},
    ]

    report = score_uc02(golden, predictions)

    assert report["classification_accuracy"] == 0.5
    assert report["low_confidence_routing_rate"] == 1.0


def test_requirement_and_test_plan_quality_findings_are_deterministic():
    assert analyze_requirement("Must respond quickly") == {
        "vague_terms": ["quickly"],
        "vague_word_count": 1,
        "decisions_needed": True,
    }
    markdown = (
        "## Meta\n## Scope\n## Test Scenarios\n## Environments\n## Test Data\n"
        "## Test Types In Scope\n## Risk Areas\n## Regression Scope\n## NFRs\n"
        "## Exit Criteria\n## Open Questions\n"
    )
    assert missing_test_plan_sections(markdown) == []
    assert "scope" in missing_test_plan_sections("## Summary")
    assert "nfrs" in missing_test_plan_sections("## Scope\n## Test Scenarios")


def test_rtm_inferred_candidates_never_count_as_covered():
    report = build_rtm(
        [
            {"requirement_id": "FR-1", "text": "forecast displays temperature summary"},
            {"requirement_id": "FR-2", "text": "forecast displays humidity details"},
            {"requirement_id": "FR-3", "text": "users save favorite cities"},
        ],
        [
            {
                "case_id": "TC-1",
                "requirement_id": "FR-1",
                "title": "forecast displays temperature summary and humidity details",
            }
        ],
    )

    assert report["requirements"][0]["status"] == "exact"
    assert report["requirements"][1]["status"] == "inferred_only"
    assert report["requirements"][1]["covered"] is False
    assert report["requirements"][2]["status"] == "gap"


def test_readiness_report_does_not_expose_api_key():
    report = make_readiness_report(
        http_status=200,
        mode="demo",
        api_key="DEMO_MODE",
    )
    serialized = str(report)

    assert report["go"] is True
    assert report["api_key_set"] is True
    assert "DEMO_MODE" not in serialized
    assert report["api_key_is_demo_placeholder"] is True


def test_readiness_no_go_when_live_key_is_configured():
    report = make_readiness_report(
        http_status=200,
        mode="demo",
        api_key="DEMO_MODE",
        other_api_keys=("real-secret-value",),
    )

    assert report["go"] is False
    assert "real-secret-value" not in str(report)


def test_readiness_rejects_non_http_url_without_connecting():
    assert _get_status("file:///etc/passwd", 1) == (None, "invalid_url")


def test_triage_groups_normalized_errors_without_secrets_or_paths():
    events = [
        {
            "case_id": "TC-1",
            "error_type": "TimeoutError",
            "message": "Request failed at C:\\temp\\a.py after 12 sec token=abc",
        },
        {
            "case_id": "TC-2",
            "error_type": "TimeoutError",
            "message": "Request failed at C:\\temp\\b.py after 30 sec token=def",
        },
    ]

    groups = group_failures(events)

    assert len(groups) == 1
    assert groups[0]["count"] == 2
    assert "abc" not in groups[0]["signature"]
    assert "C:\\temp" not in groups[0]["signature"]
    assert normalize_error_signature("ValueError", "bad id 42") == "valueerror: bad id <n>"


def test_release_readiness_is_computed_from_explicit_metrics():
    metrics = {
        "tests_total": 100,
        "tests_failed": 0,
        "coverage_percent": 90,
        "classification_accuracy": 0.9,
        "ambiguity_accuracy": 0.85,
        "schema_failures": 0,
        "security_findings": 0,
    }

    report = calculate_readiness(metrics)

    assert report["decision"] == "READY"
    assert report["readiness_percent"] == 100
    assert report["source"].startswith("supplied metrics")


def test_release_readiness_fails_missing_measurements():
    assert calculate_readiness({})["decision"] == "NOT_READY"
