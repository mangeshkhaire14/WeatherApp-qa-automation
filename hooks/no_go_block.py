"""Block command execution unless the latest readiness pre-flight is GO."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from hooks.common import emit, permission_result, read_event

EXECUTION_TOOLS = {"bash", "run", "runcommand", "execute"}


def evaluate_event(event: dict[str, Any], readiness_file: str | Path) -> tuple[bool, str]:
    tool_name = str(event.get("tool_name", "")).lower()
    if tool_name not in EXECUTION_TOOLS:
        return True, "tool is not an execution tool"
    try:
        readiness: Any = json.loads(Path(readiness_file).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return False, f"readiness state unavailable: {exc}"
    if not isinstance(readiness, dict) or readiness.get("go") is not True:
        return False, "execution blocked: readiness pre-flight is not GO"
    return True, "readiness pre-flight is GO"


def main() -> int:
    try:
        event = read_event()
        allowed, reason = evaluate_event(event, os.environ.get("STLC_READINESS_FILE", "state/readiness.json"))
    except (ValueError, json.JSONDecodeError) as exc:
        allowed, reason = False, f"invalid hook event: {exc}"
    emit(permission_result(allowed, reason))
    return 0 if allowed else 2


if __name__ == "__main__":
    raise SystemExit(main())
