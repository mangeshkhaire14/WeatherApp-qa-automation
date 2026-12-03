"""Reject pytest tests without assertions or with time.sleep calls."""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path


def inspect_test_file(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError) as exc:
        return [f"{path}: cannot parse test file: {exc}"]

    findings = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or not node.name.startswith("test_"):
            continue
        body_nodes = list(ast.walk(node))
        has_assert = any(isinstance(item, ast.Assert) for item in body_nodes)
        has_raises = any(
            isinstance(item, ast.Call)
            and isinstance(item.func, ast.Attribute)
            and item.func.attr == "raises"
            for item in body_nodes
        )
        if not has_assert and not has_raises:
            findings.append(f"{path}:{node.lineno}: {node.name} has no assert statement")
        for item in body_nodes:
            if isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute) and item.func.attr == "sleep":
                findings.append(f"{path}:{item.lineno}: {node.name} calls sleep()")
    return findings


def inspect_paths(paths: list[Path]) -> list[str]:
    files = [path for item in paths for path in ([item] if item.is_file() else item.rglob("test_*.py"))]
    return [finding for path in files for finding in inspect_test_file(path)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()

    findings = inspect_paths(args.paths)
    print(json.dumps({"valid": not findings, "findings": findings}, indent=2))
    return 0 if not findings else 1


if __name__ == "__main__":
    raise SystemExit(main())
