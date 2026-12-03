"""Persist and enforce per-run turn, iteration, and token budgets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.budgets import advance_budget


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--phase", required=True)
    parser.add_argument("--max-turns", type=int, default=40)
    parser.add_argument("--max-iterations", type=int, default=3)
    parser.add_argument("--phase-token-budget", type=int, default=20000)
    parser.add_argument("--tokens-added", type=int, default=0)
    args = parser.parse_args()

    try:
        state = json.loads(args.state.read_text(encoding="utf-8")) if args.state.exists() else {}
        updated, errors = advance_budget(
            state,
            args.phase,
            max_turns=args.max_turns,
            max_iterations=args.max_iterations,
            phase_token_budget=args.phase_token_budget,
            tokens_added=args.tokens_added,
        )
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"allowed": False, "errors": [str(exc)]}, indent=2))
        return 2

    if not errors:
        args.state.parent.mkdir(parents=True, exist_ok=True)
        args.state.write_text(json.dumps(updated, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"allowed": not errors, "state": updated, "errors": errors}, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
