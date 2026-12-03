"""Append metadata-only JSONL records for completed tool calls."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from hooks.common import emit, read_event


def trace_record(event: dict[str, Any]) -> dict[str, Any]:
    tool_input = event.get("tool_input")
    tool_response = event.get("tool_response")
    duration = event.get("duration_ms")
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "run_id": event.get("session_id") or os.environ.get("STLC_RUN_ID", "unknown"),
        "hook_event": event.get("hook_event_name", "PostToolUse"),
        "tool_name": str(event.get("tool_name", "unknown")),
        "input_fields": sorted(tool_input.keys()) if isinstance(tool_input, dict) else [],
        "success": not (isinstance(tool_response, dict) and tool_response.get("is_error") is True),
        "duration_ms": duration if isinstance(duration, (int, float)) and duration >= 0 else None,
    }


def append_trace(event: dict[str, Any], path: str | Path) -> dict[str, Any]:
    record = trace_record(event)
    trace_path = Path(path)
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    with trace_path.open("a", encoding="utf-8") as output:
        output.write(json.dumps(record, sort_keys=True) + "\n")
    return record


def main() -> int:
    try:
        event = read_event()
        path = os.environ.get("STLC_TRACE_FILE", "logs/tool-trace.jsonl")
        record = append_trace(event, path)
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    emit({"continue": True, "trace": record})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
