"""Shared stdin/stdout helpers for standalone Claude Code hooks."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO


def read_event(stream: TextIO | None = None) -> dict[str, Any]:
    """Read one hook event and reject malformed top-level values."""
    event = json.load(stream or sys.stdin)
    if not isinstance(event, dict):
        raise ValueError("hook event must be a JSON object")
    return event


def permission_result(allowed: bool, reason: str) -> dict[str, Any]:
    decision = "allow" if allowed else "deny"
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }


def emit(result: dict[str, Any], stream: TextIO | None = None) -> None:
    output = stream or sys.stdout
    json.dump(result, output, separators=(",", ":"))
    output.write("\n")
