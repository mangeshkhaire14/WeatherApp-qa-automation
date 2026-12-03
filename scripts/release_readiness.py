"""Compute release readiness from a JSON metrics file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.release_readiness import calculate_readiness


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metrics", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--minimum-coverage", type=float, default=85.0)
    parser.add_argument("--minimum-classification-accuracy", type=float, default=0.85)
    parser.add_argument("--minimum-ambiguity-accuracy", type=float, default=0.8)
    args = parser.parse_args()

    metrics = json.loads(args.metrics.read_text(encoding="utf-8"))
    report = calculate_readiness(
        metrics,
        minimum_coverage=args.minimum_coverage,
        minimum_classification_accuracy=args.minimum_classification_accuracy,
        minimum_ambiguity_accuracy=args.minimum_ambiguity_accuracy,
    )
    serialized = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return 0 if report["decision"] == "READY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
