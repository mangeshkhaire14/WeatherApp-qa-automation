"""UC-04: change impact from a git diff and a component map.

Facts (files changed, which component a file belongs to) come from git and the map.
Inferences (features and tests that may be affected) are labelled 'inferred' and cite
the map row they come from. Files that match no component are reported as unmapped,
never silently dropped.
"""

from __future__ import annotations

import fnmatch
import re
import subprocess
from pathlib import Path
from typing import Any

_SEPARATOR = re.compile(r"^\s*\|?\s*:?-{2,}")


def parse_component_map(markdown: str) -> list[dict[str, Any]]:
    """Read rows of a table with columns: Component | Paths | Features | Tests.

    Cells with several globs use commas. Each component records the line it came from.
    """
    components: list[dict[str, Any]] = []
    in_map_table = False
    for number, line in enumerate(markdown.splitlines(), start=1):
        if not line.strip().startswith("|"):
            in_map_table = False
            continue
        cells = [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
        if not in_map_table:
            in_map_table = [cell.lower() for cell in cells] == ["component", "paths", "features", "tests"]
            continue
        if _SEPARATOR.match(line):
            continue
        component, paths, features, tests = (cells + ["", "", "", ""])[:4]
        if not component:
            continue
        components.append(
            {
                "name": component,
                "path_globs": [item.strip() for item in paths.split(",") if item.strip()],
                "features": [item.strip() for item in features.split(",") if item.strip()],
                "test_globs": [item.strip() for item in tests.split(",") if item.strip()],
                "source_ref": f"{number}",
            }
        )
    return components


def changed_files_from_git(repo: Path, base: str, head: str) -> list[str]:
    """List changed paths between two refs. Read-only: runs 'git diff --name-only' with no shell."""
    result = subprocess.run(
        ["git", "-C", str(repo), "diff", "--name-only", base, head],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def _matches(path: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, pattern) for pattern in globs)


def analyze(
    ticket: str,
    range_label: str,
    changed_files: list[str],
    component_map: list[dict[str, Any]],
    map_source: str,
) -> dict[str, Any]:
    facts = [{"statement": f"{path} changed", "source_ref": f"git:{range_label}:{path}"} for path in changed_files]

    by_component: dict[str, list[str]] = {}
    unmapped: list[str] = []
    for path in changed_files:
        owners = [c for c in component_map if _matches(path, c["path_globs"])]
        if not owners:
            unmapped.append(path)
        for owner in owners:
            by_component.setdefault(owner["name"], []).append(path)

    components = [{"name": name, "changed_files": sorted(files)} for name, files in sorted(by_component.items())]

    inferences: list[dict[str, Any]] = []
    tests: dict[str, dict[str, Any]] = {}
    for owner in component_map:
        if owner["name"] not in by_component:
            continue
        for feature in owner["features"]:
            inferences.append(
                {
                    "statement": f"feature '{feature}' may be affected via component '{owner['name']}'",
                    "basis_refs": [f"{map_source}#L{owner['source_ref']}"],
                    "confidence": "medium",
                }
            )
        for glob in owner["test_globs"]:
            tests.setdefault(
                glob,
                {
                    "test_path": glob,
                    "reason": f"component '{owner['name']}' changed",
                    "link_type": "inferred",
                    "source_refs": [f"{map_source}#L{owner['source_ref']}"],
                },
            )

    return {
        "ticket": ticket,
        "range": range_label,
        "facts": facts,
        "components": components,
        "inferences": inferences,
        "tests_to_rerun": sorted(tests.values(), key=lambda item: item["test_path"]),
        "unmapped_files": sorted(unmapped),
        "summary": {
            "changed_file_count": len(changed_files),
            "component_count": len(components),
            "unmapped_file_count": len(unmapped),
        },
    }
