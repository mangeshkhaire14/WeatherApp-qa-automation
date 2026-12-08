"""Compute the Phase 5 automation verdict from a reviewer's findings. Exit 0 when the review is written.

Usage:
  py -m scripts.review_automation --ticket <TICKET> --manifest <ph4_automation_manifest.json> \
      --findings <findings.json> --iteration <n> --output <review.json>

findings.json: a JSON array of {"severity", "finding", "source_refs"}. Each source_ref must be a case ID
from the manifest's case_ids or a file path listed in the manifest. The verdict uses the template rules
(qa_pipeline.test_review.verdict); the reviewer proposes findings, the code decides.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from qa_pipeline.test_review import check_references, verdict


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--findings", type=Path, required=True)
    parser.add_argument("--iteration", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    manifest_bytes = args.manifest.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    findings = json.loads(args.findings.read_text(encoding="utf-8"))

    case_ids = {cid for item in manifest.get("files", []) for cid in item.get("case_ids", [])}
    file_paths = {item["path"] for item in manifest.get("files", [])}
    errors = check_references(findings, case_ids, file_paths)
    if errors:
        print(json.dumps({"valid": False, "errors": errors}, indent=2))
        return 1

    status, cap = verdict(findings, args.iteration)
    document = {
        "ticket_id": args.ticket,
        "status": status,
        "iteration": args.iteration,
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "findings": findings,
    }
    if cap:
        document["cap_applied"] = cap
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"valid": True, "status": status, "cap_applied": cap, "output": str(args.output)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
