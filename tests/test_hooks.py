import json
from datetime import datetime, timezone

from hooks.approval_gate import evaluate_event
from hooks.no_go_block import evaluate_event as evaluate_readiness_event
from hooks.trace import append_trace
from hooks.write_guard import check_write_target, evaluate_event as evaluate_write_event


def test_write_guard_allows_only_agent_folder_and_orchestrator_state(tmp_path):
    root = tmp_path / "docs" / "artifacts"

    assert check_write_target(root / "SCRUM-1" / "test-strategist" / "ph0.json", "test-strategist", root)[0]
    assert not check_write_target(root / "SCRUM-1" / "qa-reviewer" / "review.json", "test-strategist", root)[0]
    assert check_write_target(root / ".state" / "run.json", "orchestrator", root)[0]
    assert not check_write_target(root / ".state" / "run.json", "test-strategist", root)[0]


def test_write_guard_rejects_path_escape_and_shell_mutation(tmp_path):
    root = tmp_path / "docs" / "artifacts"
    assert not check_write_target(tmp_path / "outside.json", "test-strategist", root)[0]

    allowed, reason = evaluate_write_event(
        {"tool_name": "Bash", "tool_input": {"command": "rm -rf docs/artifacts"}},
        agent="test-strategist",
        artifact_root=root,
    )
    assert not allowed
    assert "allowlist" in reason

    allowed, _ = evaluate_write_event(
        {"tool_name": "Bash", "tool_input": {"command": "python -m pytest tests"}},
        agent="test-strategist",
        artifact_root=root,
    )
    assert allowed

    allowed, _ = evaluate_write_event(
        {"tool_name": "Bash", "tool_input": {"command": "python -c 'Path(\"x\").write_text(\"bad\")'"}},
        agent="test-strategist",
        artifact_root=root,
    )
    assert not allowed


def test_approval_gate_denies_then_accepts_exact_approved_action(tmp_path):
    event = {
        "tool_name": "mcp__atlassian__jira_create_issue",
        "tool_input": {"project": "SCRUM", "summary": "Test defect"},
    }

    allowed, reason = evaluate_event(event, tmp_path)
    assert not allowed
    action_id = reason.split("id=", 1)[1].split(";", 1)[0]
    expected_what = "mcp__atlassian__jira_create_issue mutation"
    (tmp_path / f"{action_id}.json").write_text(
        json.dumps({"who": "reviewer", "what": expected_what, "when": datetime.now(timezone.utc).isoformat()}),
        encoding="utf-8",
    )

    assert evaluate_event(event, tmp_path) == (True, "matching approval record found")


def test_approval_gate_redacts_secrets_from_denial_reason(tmp_path):
    event = {"tool_name": "Bash", "tool_input": {"command": "git push origin main TOKEN=do-not-log"}}

    allowed, reason = evaluate_event(event, tmp_path)

    assert not allowed
    assert "do-not-log" not in reason
    assert "TOKEN=<redacted>" in reason


def test_readiness_gate_blocks_execution_until_go(tmp_path):
    readiness_path = tmp_path / "readiness.json"
    event = {"tool_name": "Bash", "tool_input": {"command": "pytest"}}

    assert not evaluate_readiness_event(event, readiness_path)[0]
    readiness_path.write_text(json.dumps({"go": True}), encoding="utf-8")
    assert evaluate_readiness_event(event, readiness_path) == (True, "readiness pre-flight is GO")
    assert evaluate_readiness_event({"tool_name": "Read"}, readiness_path)[0]


def test_trace_records_metadata_without_tool_contents(tmp_path):
    trace_path = tmp_path / "logs" / "trace.jsonl"
    event = {
        "session_id": "run-1",
        "tool_name": "Bash",
        "tool_input": {"command": "echo API_KEY=secret-value"},
        "tool_response": {"is_error": False, "text": "private output"},
        "duration_ms": 12,
    }

    record = append_trace(event, trace_path)
    stored = trace_path.read_text(encoding="utf-8")

    assert record["run_id"] == "run-1"
    assert record["input_fields"] == ["command"]
    assert "secret-value" not in stored
    assert "private output" not in stored
    assert json.loads(stored)["duration_ms"] == 12
