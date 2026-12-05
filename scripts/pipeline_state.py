"""Coordinator-only state updates for one ticket run.

  init    --artifact-root docs/artifacts --ticket T --ticket-type Story --phase-set classification,test-plan
  set     --artifact-root docs/artifacts --ticket T --phase test-plan --status completed --artifact ph1_test_plan.md
  correct --artifact-root docs/artifacts --ticket T --phase classification --text "..."
Every command also rewrites .state/summary.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.pipeline_state import (
    init_state,
    load_state,
    record_correction,
    render_summary,
    save_state,
    set_phase,
    state_path,
    summary_path,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "set", "correct"):
        p = sub.add_parser(name)
        p.add_argument("--artifact-root", type=Path, required=True)
        p.add_argument("--ticket", required=True)
    init_p = sub.choices["init"]
    init_p.add_argument("--ticket-type", required=True)
    init_p.add_argument("--phase-set", required=True, help="comma-separated phase names in order")
    set_p = sub.choices["set"]
    set_p.add_argument("--phase", required=True)
    set_p.add_argument("--status", required=True)
    set_p.add_argument("--artifact")
    corr_p = sub.choices["correct"]
    corr_p.add_argument("--phase", required=True)
    corr_p.add_argument("--text", required=True)
    args = parser.parse_args()

    path = state_path(args.artifact_root, args.ticket)
    try:
        if args.command == "init":
            if path.exists():
                raise ValueError(f"state already exists: {path}; refusing to overwrite")
            state = init_state(args.ticket, args.ticket_type, [p.strip() for p in args.phase_set.split(",") if p.strip()])
        else:
            state = load_state(path)
            if args.command == "set":
                state = set_phase(state, args.phase, args.status, args.artifact)
            else:
                state = record_correction(state, args.phase, args.text)
    except (ValueError, OSError, KeyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2

    save_state(path, state)
    summary_path(args.artifact_root, args.ticket).write_text(render_summary(state), encoding="utf-8")
    print(json.dumps({"ok": True, "state": path.as_posix(), "current_phase": state["current_phase"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
