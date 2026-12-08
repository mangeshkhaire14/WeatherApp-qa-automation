"""Phase 2 gate for one ticket. Writes .state/validation_phase2.json and exits 1 on failure.

Usage:
  py -m scripts.validate_phase2 <TICKET> --not-testable-demo <requirement-id> [--not-testable-demo ...]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.phase2_gate import validate_ticket


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ticket")
    parser.add_argument("--artifact-root", type=Path, default=Path("docs/artifacts"))
    parser.add_argument("--not-testable-demo", action="append", default=[])
    args = parser.parse_args()

    report = validate_ticket(args.artifact_root, args.ticket, set(args.not_testable_demo))
    state_dir = args.artifact_root / args.ticket / ".state"
    if state_dir.is_dir():
        (state_dir / "validation_phase2.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
