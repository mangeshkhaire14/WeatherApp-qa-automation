"""Score UC-04 impact analysis against real SUT commits.

Runs git diff (read-only) in the SUT repository for each golden case and checks that the impact
report names the expected components, tests and unmapped files, and that facts and inferences are
labelled. The expectations are QA-team judgments written before the run; they are not a second
human review.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from qa_pipeline.impact import analyze, changed_files_from_git, parse_component_map

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SUT = ROOT.parent / "WeatherAppAIDemo"
DEFAULT_MAP = ROOT / ".claude" / "skills" / "change-impact" / "component-map.md"


def score_cases(
    golden: list[dict[str, Any]],
    sut_repo: Path,
    component_map_path: Path = DEFAULT_MAP,
) -> dict[str, Any]:
    component_map = parse_component_map(component_map_path.read_text(encoding="utf-8"))
    results = []
    component_hits = component_total = 0
    test_hits = test_total = 0
    unmapped_hits = unmapped_total = 0
    labelling_ok = 0

    for case in golden:
        changed = changed_files_from_git(sut_repo, case["base"], case["head"])
        report = analyze(case["case_id"], f"{case['base']}..{case['head']}", changed, component_map,
                         component_map_path.as_posix())
        names = {c["name"] for c in report["components"]}
        tests = {t["test_path"] for t in report["tests_to_rerun"]}

        comp_found = [name for name in case["expected_components"] if name in names]
        test_found = [name for name in case["expected_tests_include"] if name in tests]
        unmapped_found = [name for name in case["expected_unmapped"] if name in report["unmapped_files"]]
        component_hits += len(comp_found)
        component_total += len(case["expected_components"])
        test_hits += len(test_found)
        test_total += len(case["expected_tests_include"])
        unmapped_hits += len(unmapped_found)
        unmapped_total += len(case["expected_unmapped"])

        labelled = all(t["link_type"] == "inferred" for t in report["tests_to_rerun"]) and (
            len(report["facts"]) == len(changed)
        )
        labelling_ok += int(labelled)
        results.append(
            {
                "case_id": case["case_id"],
                "changed_file_count": len(changed),
                "components_found": sorted(names),
                "missing_components": [n for n in case["expected_components"] if n not in names],
                "missing_tests": [t for t in case["expected_tests_include"] if t not in tests],
                "missing_unmapped": [u for u in case["expected_unmapped"] if u not in report["unmapped_files"]],
                "facts_and_inferences_labelled": labelled,
            }
        )

    count = len(golden)
    return {
        "cases": count,
        "component_recall": round(component_hits / component_total, 4) if component_total else None,
        "test_recall": round(test_hits / test_total, 4) if test_total else None,
        "unmapped_recall": round(unmapped_hits / unmapped_total, 4) if unmapped_total else None,
        "labelling_rate": round(labelling_ok / count, 4) if count else 0.0,
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sut", type=Path, default=DEFAULT_SUT, help="SUT repository (read only)")
    parser.add_argument("--golden", type=Path, default=Path(__file__).with_name("golden.json"))
    parser.add_argument("--component-map", type=Path, default=DEFAULT_MAP)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    report = score_cases(json.loads(args.golden.read_text(encoding="utf-8")), args.sut, args.component_map)
    serialized = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
