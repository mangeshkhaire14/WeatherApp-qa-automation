"""Pipeline run state for one ticket: phase status, user corrections, and a rolling summary.

Only the coordinator writes this state. Subagents never touch it. The state file lives at
docs/artifacts/<TICKET>/.state/pipeline_state_<TICKET>.json and the rolling summary at
docs/artifacts/<TICKET>/.state/summary.md. The summary is rewritten at each phase end so a
later session starts from it, not from the raw history.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PHASE_STATUSES = ("pending", "in_progress", "awaiting_confirmation", "completed", "blocked")
TELEMETRY_NOT_CAPTURED = "not captured: manual or subagent run, no orchestrator telemetry"


def state_path(artifact_root: Path, ticket: str) -> Path:
    return artifact_root / ticket / ".state" / f"pipeline_state_{ticket}.json"


def summary_path(artifact_root: Path, ticket: str) -> Path:
    return artifact_root / ticket / ".state" / "summary.md"


def init_state(ticket: str, ticket_type: str, phase_set: list[str]) -> dict[str, Any]:
    if not phase_set:
        raise ValueError("phase_set must not be empty")
    return {
        "ticket": ticket,
        "ticket_type": ticket_type,
        "phase_set": list(phase_set),
        "current_phase": phase_set[0],
        "phases": {name: {"status": "pending", "artifact": None} for name in phase_set},
        "user_corrections": [],
        "telemetry": TELEMETRY_NOT_CAPTURED,
        "updated_at": _now(),
    }


def set_phase(state: dict[str, Any], phase: str, status: str, artifact: str | None = None) -> dict[str, Any]:
    if phase not in state["phases"]:
        raise ValueError(f"phase {phase!r} is not in phase_set {state['phase_set']}")
    if status not in PHASE_STATUSES:
        raise ValueError(f"status {status!r} is not one of {PHASE_STATUSES}")
    entry = state["phases"][phase]
    entry["status"] = status
    if artifact is not None:
        entry["artifact"] = artifact
    if status == "completed":
        following = state["phase_set"][state["phase_set"].index(phase) + 1:]
        state["current_phase"] = following[0] if following else "done"
    else:
        state["current_phase"] = phase
    state["updated_at"] = _now()
    return state


def record_correction(state: dict[str, Any], phase: str, text: str) -> dict[str, Any]:
    """Record a correction the user made. Stored verbatim, as the user wrote it."""
    if not text.strip():
        raise ValueError("correction text must not be empty")
    state["user_corrections"].append({"phase": phase, "text": text.strip(), "recorded_at": _now()})
    state["updated_at"] = _now()
    return state


def render_summary(state: dict[str, Any]) -> str:
    lines = [
        f"# Run summary: {state['ticket']}",
        "",
        f"- Ticket type: {state['ticket_type']}",
        f"- Current phase: {state['current_phase']}",
        f"- Updated: {state['updated_at']}",
        "",
        "## Phases",
    ]
    for name in state["phase_set"]:
        entry = state["phases"][name]
        artifact = f" ({entry['artifact']})" if entry.get("artifact") else ""
        lines.append(f"- {name}: {entry['status']}{artifact}")
    lines += ["", "## User corrections"]
    if state["user_corrections"]:
        lines += [f"- [{item['phase']}] {item['text']}" for item in state["user_corrections"]]
    else:
        lines.append("- none")
    lines += ["", "## Telemetry", f"- {state['telemetry']}", ""]
    return "\n".join(lines)


def load_state(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
