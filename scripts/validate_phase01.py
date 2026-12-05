"""Phase 0 + Phase 1 gate for one ticket. Writes .state/validation_phase01.json and exits 1 on failure."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.phase01_gate import validate_ticket


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticket")
    parser.add_argument("--artifact-root", type=Path, default=Path("docs/artifacts"))
    args = parser.parse_args()

    report = validate_ticket(args.artifact_root, args.ticket)
    state_dir = args.artifact_root / args.ticket / ".state"
    if state_dir.is_dir():
        (state_dir / "validation_phase01.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
