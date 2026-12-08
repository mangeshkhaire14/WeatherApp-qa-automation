"""Restrict direct agent file edits to that agent's artifact directory."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
from pathlib import Path
from typing import Any

from hooks.common import emit, permission_result, read_event

DIRECT_WRITE_TOOLS = {"write", "edit", "multiedit", "notebookedit"}
SHELL_META = re.compile(r"[\r\n;&|<>`] |\$\(", re.X)
SAFE_PYTHON_MODULES = {
    "pytest",
    "flake8",
    "bandit",
    "scripts.validate_artifact",
    "scripts.check_test_plan",
    "scripts.analyze_requirements",
    "scripts.build_rtm",
    "scripts.triage_failures",
    "scripts.release_readiness",
    "scripts.cost_summary",
    "scripts.loop_counter",
    "scripts.readiness_preflight",
    "scripts.pipeline_state",
    "scripts.validate_phase01",
    "scripts.extract_requirements",
    "scripts.verify_extraction",
    "scripts.review_requirements",
    "scripts.classify_ticket",
    "scripts.knowledge_tool",
    "scripts.impact_analysis",
    "scripts.validate_phase2",
    "scripts.check_test_cases",
    "scripts.review_test_cases",
    "scripts.check_automation",
    "scripts.review_automation",
}
# The Phase 0/1 coordinator is the orchestrator: it owns the ticket's top-level files and .state.
ORCHESTRATOR_AGENTS = {"orchestrator", "classify-and-plan", "phase25-coordinator"}
# Agents that may write to shared automation folders in the repo (relative to the repo root).
# Ticket tests go under <folder>/tests/<TICKET>/; shared pages, fixtures and utils sit beside them.
AUTOMATION_AGENTS = {"ph04-automation-author": ("automation/api", "automation/ui")}
SAFE_GIT_COMMANDS = {"status", "diff", "show", "log"}
SAFE_COMMANDS = {"cat", "dir", "find", "get-childitem", "get-content", "grep", "head", "ls", "pwd", "rg", "tail", "type", "wc"}


def _safe_shell_command(command: str) -> bool:
    if not command.strip() or SHELL_META.search(command):
        return False
    try:
        tokens = shlex.split(command)
    except ValueError:
        return False
    if not tokens:
        return False
    executable = Path(tokens[0]).name.lower().removesuffix(".exe")
    arguments = tokens[1:]
    if executable == "git":
        return bool(arguments) and arguments[0] in SAFE_GIT_COMMANDS
    if executable in {"python", "python3", "py"}:
        return len(arguments) >= 2 and arguments[0] == "-m" and arguments[1] in SAFE_PYTHON_MODULES
    return executable in SAFE_COMMANDS or executable in {"pytest", "flake8", "bandit"}


def _under(path: Path, base: Path) -> bool:
    try:
        path.relative_to(base)
    except ValueError:
        return False
    return True


def check_write_target(
    target: str,
    agent: str,
    artifact_root: str | Path,
    repo_root: str | Path | None = None,
) -> tuple[bool, str]:
    """Allow writes only to docs/artifacts/<ticket>/<agent>/, orchestrator .state, or the agent's automation folders."""
    if not agent or agent in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]+", agent):
        return False, "STLC_AGENT must name the active agent"

    root = Path(artifact_root).expanduser().resolve()
    repo = Path(repo_root or Path.cwd()).expanduser().resolve()
    path = Path(target).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    resolved = path.resolve()
    for folder in AUTOMATION_AGENTS.get(agent, ()):
        if _under(resolved, (repo / folder).resolve()):
            return True, f"automation folder write allowed for {agent!r}"
    try:
        relative = resolved.relative_to(root)
    except ValueError:
        return False, "write target is outside the artifact root"

    if relative.parts[0] == ".state":
        if agent in ORCHESTRATOR_AGENTS and len(relative.parts) > 1:
            return True, "orchestrator state write allowed"
        return False, "only the orchestrator may write to .state"
    if len(relative.parts) >= 3 and relative.parts[1] == ".state":
        if agent in ORCHESTRATOR_AGENTS:
            return True, "orchestrator ticket state write allowed"
        return False, "only the orchestrator may write to .state"
    if len(relative.parts) == 2 and agent in ORCHESTRATOR_AGENTS:
        return True, "orchestrator top-level ticket file allowed"
    if len(relative.parts) < 3:
        return False, "write target must be inside a ticket/agent directory"
    ticket, owner = relative.parts[:2]
    if ticket in {".", ".."}:
        return False, "invalid ticket artifact path"
    if owner == agent:
        return True, "agent artifact write allowed"
    return False, f"agent {agent!r} may not write to {owner!r} artifacts"


def evaluate_event(
    event: dict[str, Any],
    *,
    agent: str,
    artifact_root: str | Path,
    repo_root: str | Path | None = None,
) -> tuple[bool, str]:
    tool_name = str(event.get("tool_name", "")).lower()
    tool_input = event.get("tool_input") or {}
    if tool_name in DIRECT_WRITE_TOOLS:
        if not isinstance(tool_input, dict):
            return False, "write tool input must be an object"
        target = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("notebook_path")
        if not isinstance(target, str):
            return False, "write tool did not provide a target path"
        return check_write_target(target, agent, artifact_root, repo_root)

    if tool_name == "bash" and isinstance(tool_input, dict):
        command = str(tool_input.get("command", ""))
        if not _safe_shell_command(command):
            return False, "shell command is not in the write guard's read-only/quality-gate allowlist"
    return True, "tool does not perform a guarded direct write"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PreToolUse write guard. Identity: --agent, else STLC_AGENT.")
    parser.add_argument("--agent", default=None, help="active agent name, hardcoded per agent in its hook command")
    args = parser.parse_args(argv)
    try:
        event = read_event()
        allowed, reason = evaluate_event(
            event,
            agent=args.agent or os.environ.get("STLC_AGENT", ""),
            artifact_root=os.environ.get("STLC_ARTIFACT_ROOT", "docs/artifacts"),
        )
    except (ValueError, json.JSONDecodeError) as exc:
        allowed, reason = False, f"invalid hook event: {exc}"
    emit(permission_result(allowed, reason))
    return 0 if allowed else 2


if __name__ == "__main__":
    raise SystemExit(main())
