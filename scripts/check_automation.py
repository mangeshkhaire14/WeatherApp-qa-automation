"""Check Phase 4 automation code against the Phase 2 cases and manifest. Exit 0 when valid.

Usage:
  py -m scripts.check_automation --cases <ph2_test_cases.json> --manifest <ph4_automation_manifest.json> \
      [--repo-root <dir>]

Manifest file paths are relative to --repo-root (default: current directory).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.automation import check_automation


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    args = parser.parse_args()

    cases_doc = json.loads(args.cases.read_text(encoding="utf-8"))
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    code = {}
    for item in manifest.get("files", []):
        path = args.repo_root / item["path"]
        if path.is_file():
            code[item["path"]] = path.read_bytes()
    result = check_automation(cases_doc, manifest, code)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
