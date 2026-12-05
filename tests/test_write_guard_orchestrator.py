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
