"""Iteration, turn, and per-phase token budget enforcement."""

from __future__ import annotations

from typing import Any


def advance_budget(
    state: dict[str, Any],
    phase: str,
    *,
    max_turns: int,
    max_iterations: int,
    phase_token_budget: int,
    tokens_added: int = 0,
) -> tuple[dict[str, Any], list[str]]:
    """Return updated counters, or the unchanged state with limit errors."""
    if min(max_turns, max_iterations, phase_token_budget, tokens_added) < 0:
        raise ValueError("Budget values cannot be negative")

    iterations = state.get("phase_iterations", {}).get(phase, 0)
    turns = state.get("turn_count", 0)
    phase_tokens = state.get("phase_tokens", {}).get(phase, 0)
    errors = []
    if turns + 1 > max_turns:
        errors.append(f"max-turns exceeded ({max_turns})")
    if iterations + 1 > max_iterations:
        errors.append(f"iteration cap exceeded ({max_iterations}) for {phase}")
    if phase_tokens + tokens_added > phase_token_budget:
        errors.append(f"token budget exceeded ({phase_token_budget}) for {phase}")
    if errors:
        return state, errors

    updated = {
        **state,
        "turn_count": turns + 1,
        "phase_iterations": {**state.get("phase_iterations", {}), phase: iterations + 1},
        "phase_tokens": {**state.get("phase_tokens", {}), phase: phase_tokens + tokens_added},
    }
    return updated, []
