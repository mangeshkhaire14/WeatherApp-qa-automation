"""Phase 4 checks: generated automation code against the Phase 2 cases and its manifest.

Rules (deterministic, no model judgement):
- Every planned case ID appears in code and in the manifest's case_ids for some file.
- No case that is not_tested_demo_mode or blocked_decision appears in any generated file.
- Every case ID mentioned in code or manifest exists in the cases file.
- Each manifest file's sha256 matches the file's bytes, so the manifest describes the code.
- No hard waits (time.sleep, waitForTimeout) and no live OpenWeatherMap host (demo mode only).
"""

from __future__ import annotations

import hashlib
import re
from typing import Any

HARD_WAIT = re.compile(r"time\.sleep\(|waitForTimeout\(")
LIVE_HOST = re.compile(r"api\.openweathermap\.org")
CASE_ID_IN_TEXT = r"{ticket}-TC-\d{{3}}"


def check_automation(
    cases_doc: dict[str, Any],
    manifest: dict[str, Any],
    code: dict[str, bytes],
) -> dict[str, Any]:
    """code maps each manifest path to the file's bytes. Returns valid, errors and coverage."""
    errors: list[str] = []
    ticket = cases_doc["ticket"]
    cases = {case["id"]: case for case in cases_doc["cases"]}
    excluded = {cid for cid, case in cases.items() if case["status"] != "planned"}
    planned = set(cases) - excluded
    id_pattern = re.compile(CASE_ID_IN_TEXT.format(ticket=re.escape(ticket)))

    deferred = {item["case_id"]: item["reason"] for item in manifest.get("deferred", [])}
    for cid in deferred:
        if cid not in planned:
            errors.append(f"deferred case {cid} is not a planned case")
    manifest_files = {item["path"]: item for item in manifest.get("files", [])}
    if set(manifest_files) != set(code):
        errors.append("manifest files do not match the files on disk")

    covered: set[str] = set()
    for path, item in manifest_files.items():
        data = code.get(path)
        if data is None:
            errors.append(f"{path}: listed in manifest but missing")
            continue
        if hashlib.sha256(data).hexdigest() != item.get("sha256"):
            errors.append(f"{path}: sha256 does not match the file")
        text = data.decode("utf-8", errors="replace")
        for cid in item.get("case_ids", []):
            if cid not in cases:
                errors.append(f"{path}: manifest cites unknown case {cid}")
        for cid in set(id_pattern.findall(text)):
            if cid not in cases:
                errors.append(f"{path}: code cites unknown case {cid}")
            elif cid in excluded:
                errors.append(f"{path}: code implements {cid}, which is {cases[cid]['status']}")
        for cid in item.get("case_ids", []):
            if cid in planned and cid in id_pattern.findall(text):
                covered.add(cid)
            elif cid in excluded:
                errors.append(f"{path}: manifest lists {cid}, which is {cases[cid]['status']}")
        for cid in deferred:
            for line in text.splitlines():
                if cid in line and not line.lstrip().startswith(("#", "//")):
                    errors.append(f"{path}: deferred case {cid} has live code (comment it out)")
                    break
        if _shared_in_ticket_folder(path, ticket):
            errors.append(f"{path}: shared component inside the ticket folder (move to automation/)")
        for cid in item.get("case_ids", []):
            if cid in cases and "ui" in cases[cid].get("tags", []) and not _is_playwright_ts(path, text, ticket):
                errors.append(f"{path}: UI case {cid} is not a .spec.ts under automation/ui/tests/<TICKET>/ "
                              "importing @playwright/test")
        if HARD_WAIT.search(text):
            errors.append(f"{path}: hard wait found (use an explicit condition)")
        if LIVE_HOST.search(text):
            errors.append(f"{path}: live OpenWeatherMap host found (demo mode only)")

    uncovered = sorted(planned - covered - set(deferred))
    if uncovered:
        errors.append(f"planned cases without automation code: {uncovered}")
    return {
        "valid": not errors,
        "errors": errors,
        "covered_case_ids": sorted(covered),
        "uncovered_case_ids": uncovered,
    }


SHARED_DIRS = {"pages", "utils", "fixtures"}
SHARED_FILES = {"package.json", "playwright.config.ts", "tsconfig.json", "conftest.py"}


def _posix(path: str) -> str:
    return path.replace("\\", "/")


def _is_playwright_ts(path: str, text: str, ticket: str) -> bool:
    """A UI case must be a .spec.ts under automation/ui/tests/<TICKET>/ that imports @playwright/test."""
    return (
        _posix(path).startswith(f"automation/ui/tests/{ticket}/")
        and path.endswith(".spec.ts")
        and "@playwright/test" in text
    )


def _shared_in_ticket_folder(path: str, ticket: str) -> bool:
    """Shared parts (pages, utils, fixtures, config, package, conftest) must live outside automation/*/tests/<TICKET>/."""
    parts = _posix(path).split("/")
    if len(parts) < 5 or parts[0] != "automation" or parts[2] != "tests" or parts[3] != ticket:
        return False
    return bool(SHARED_DIRS & set(parts[4:])) or parts[-1] in SHARED_FILES


def file_entry(path: str, data: bytes, case_ids: list[str]) -> dict[str, Any]:
    """Build one manifest entry for a generated file."""
    return {"path": path, "sha256": hashlib.sha256(data).hexdigest(), "case_ids": sorted(case_ids)}
