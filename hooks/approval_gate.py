"""Require a matching, auditable approval before external or Git writes."""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from hooks.common import emit, permission_result, read_event

MUTATION_WORDS = ("create", "update", "delete", "transition", "comment", "edit", "publish", "add", "remove")
GIT_WRITE = re.compile(r"\bgit\s+push\b|\bgh\s+pr\s+(?:create|merge|close)\b|\bglab\s+mr\s+(?:create|merge)\b", re.I)
SECRET_VALUE = re.compile(r"(?i)\b(api[_-]?key|token|password|secret)(\s*[=:]\s*|\s+)([^\s,;]+)")
BEARER = re.compile(r"(?i)\bBearer\s+[^\s,;]+")


def _canonical_input(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _action_id(tool_name: str, tool_input: Any) -> str:
    payload = f"{tool_name}\n{_canonical_input(tool_input)}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:20]


def _description(tool_name: str, tool_input: Any) -> str:
    if tool_name.lower() == "bash" and isinstance(tool_input, dict):
        command = str(tool_input.get("command", ""))
        command = SECRET_VALUE.sub(r"\1=<redacted>", command)
        command = BEARER.sub("Bearer <redacted>", command)
        return f"Bash: {command[:180]}"
    return f"{tool_name} mutation"


def is_sensitive_action(tool_name: str, tool_input: Any) -> bool:
    lowered = tool_name.lower()
    if lowered == "bash":
        command = tool_input.get("command", "") if isinstance(tool_input, dict) else ""
        return bool(GIT_WRITE.search(str(command)))
    if any(provider in lowered for provider in ("jira", "confluence")):
        return any(word in lowered for word in MUTATION_WORDS)
    return False


def valid_approval(path: Path, expected_id: str, expected_what: str) -> bool:
    try:
        approval = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(approval, dict):
            return False
        who, what, when = (approval.get(key) for key in ("who", "what", "when"))
        if not all(isinstance(value, str) and value.strip() for value in (who, what, when)):
            return False
        if approval.get("id", expected_id) != expected_id or what != expected_what:
            return False
        return datetime.fromisoformat(when.replace("Z", "+00:00")).tzinfo is not None
    except (OSError, json.JSONDecodeError, ValueError):
        return False


def evaluate_event(event: dict[str, Any], approvals_dir: str | Path) -> tuple[bool, str]:
    tool_name = str(event.get("tool_name", ""))
    tool_input = event.get("tool_input") or {}
    if not is_sensitive_action(tool_name, tool_input):
        return True, "no approval-gated mutation detected"

    action_id = _action_id(tool_name, tool_input)
    what = _description(tool_name, tool_input)
    approval_path = Path(approvals_dir) / f"{action_id}.json"
    if valid_approval(approval_path, action_id, what):
        return True, "matching approval record found"
    return False, f"approval required: id={action_id}; what={what}; file={approval_path}"


def main() -> int:
    try:
        event = read_event()
        allowed, reason = evaluate_event(event, os.environ.get("STLC_APPROVALS_DIR", "approvals"))
    except (ValueError, json.JSONDecodeError) as exc:
        allowed, reason = False, f"invalid hook event: {exc}"
    emit(permission_result(allowed, reason))
    return 0 if allowed else 2


if __name__ == "__main__":
    raise SystemExit(main())
