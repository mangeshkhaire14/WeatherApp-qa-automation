"""Group failures by normalized error signature without retaining raw secrets."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b", re.I)
WINDOWS_PATH_RE = re.compile(r"\b[A-Za-z]:\\[^\s:]+")
UNIX_PATH_RE = re.compile(r"(?<!\w)/(?:[^\s/:]+/)*[^\s/:]+")
NUMBER_RE = re.compile(r"\b\d+\b")
SECRET_RE = re.compile(r"(?i)\b(api[_-]?key|token|password|secret)(\s*[=:]\s*|\s+)([^\s,;]+)")
BEARER_RE = re.compile(r"(?i)\bBearer\s+[^\s,;]+")


def normalize_error_signature(error_type: str, message: str) -> str:
    normalized = SECRET_RE.sub(r"\1=<redacted>", message)
    normalized = BEARER_RE.sub("Bearer <redacted>", normalized)
    normalized = UUID_RE.sub("<uuid>", normalized)
    normalized = WINDOWS_PATH_RE.sub("<path>", normalized)
    normalized = UNIX_PATH_RE.sub("<path>", normalized)
    normalized = NUMBER_RE.sub("<n>", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip().lower()
    return f"{error_type.strip().lower()}: {normalized}"


def group_failures(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for event in events:
        error_type = str(event.get("error_type") or event.get("type") or "Error")
        message = str(event.get("message") or event.get("error") or "")
        groups[normalize_error_signature(error_type, message)].append(str(event.get("case_id", "unknown")))
    return [
        {"signature": signature, "count": len(case_ids), "case_ids": sorted(case_ids)}
        for signature, case_ids in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0]))
    ]
