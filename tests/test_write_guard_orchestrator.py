"""The Phase 0/1 coordinator may write ticket top-level files and .state; subagents may not."""

from hooks.write_guard import _safe_shell_command, check_write_target

ROOT = "docs/artifacts"


def test_coordinator_may_write_ticket_top_level_file():
    allowed, _ = check_write_target("docs/artifacts/WAFC-1/ph0_classification.json", "classify-and-plan", ROOT)
    assert allowed


def test_coordinator_may_write_state():
    allowed, _ = check_write_target("docs/artifacts/WAFC-1/.state/summary.md", "classify-and-plan", ROOT)
    assert allowed


def test_subagent_may_not_write_top_level_file():
    allowed, _ = check_write_target("docs/artifacts/WAFC-1/ph1_test_plan.md", "ph01-test-plan-writer", ROOT)
    assert not allowed


def test_subagent_may_write_own_folder():
    allowed, _ = check_write_target(
        "docs/artifacts/WAFC-1/ph01-test-plan-writer/ph1_test_plan.md", "ph01-test-plan-writer", ROOT
    )
    assert allowed


def test_subagent_may_not_write_another_subagent_folder():
    allowed, _ = check_write_target(
        "docs/artifacts/WAFC-1/ph01-ticket-classifier/classification.json", "ph01-test-plan-writer", ROOT
    )
    assert not allowed


def test_subagent_may_not_write_state():
    allowed, _ = check_write_target("docs/artifacts/WAFC-1/.state/summary.md", "ph01-test-plan-writer", ROOT)
    assert not allowed


def test_pipeline_scripts_are_allowed_in_shell():
    assert _safe_shell_command("py -m scripts.pipeline_state set --ticket WAFC-1")
    assert _safe_shell_command("py -m scripts.validate_phase01 WAFC-1")
    assert _safe_shell_command("py -m scripts.extract_requirements --source a.md --output b.txt")


def test_unlisted_python_module_is_still_denied():
    assert not _safe_shell_command("py -m scripts.release_readiness_nope")


def test_phase25_coordinator_may_write_ticket_state():
    allowed, _ = check_write_target("docs/artifacts/WAFC-1/.state/gate_phase25.json", "phase25-coordinator", ROOT)
    assert allowed


def test_automation_author_may_not_write_top_level_file():
    allowed, _ = check_write_target("docs/artifacts/WAFC-1/ph1_test_plan.md", "ph04-automation-author", ROOT)
    assert not allowed


def test_automation_author_may_write_ticket_api_test():
    allowed, _ = check_write_target("automation/api/tests/WAFC-1/test_forecast.py", "ph04-automation-author", ROOT)
    assert allowed


def test_automation_author_may_write_ticket_ui_spec():
    allowed, _ = check_write_target("automation/ui/tests/WAFC-1/forecast.spec.ts", "ph04-automation-author", ROOT)
    assert allowed


def test_automation_author_may_write_shared_ui_page():
    allowed, _ = check_write_target("automation/ui/pages/search.page.ts", "ph04-automation-author", ROOT)
    assert allowed


def test_automation_author_may_not_write_outside_automation_folders():
    allowed, _ = check_write_target("src/weather_app/app.py", "ph04-automation-author", ROOT)
    assert not allowed


def test_automation_author_may_not_escape_with_traversal():
    allowed, _ = check_write_target("automation/ui/../../WeatherAppAIDemo/app.py", "ph04-automation-author", ROOT)
    assert not allowed


def test_other_agent_may_not_write_automation_folder():
    allowed, _ = check_write_target("automation/ui/tests/WAFC-1/forecast.spec.ts", "ph01-test-plan-writer", ROOT)
    assert not allowed


def test_automation_scripts_are_allowed_in_shell():
    assert _safe_shell_command("py -m scripts.check_automation --cases a.json --manifest b.json")
    assert _safe_shell_command("py -m scripts.review_automation --ticket T --manifest m --findings f --iteration 1 --output o")
