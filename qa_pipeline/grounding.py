"""Reject model findings whose quoted evidence is not present in the cited source.

Every finding in a Phase 0/1 artifact must quote its source verbatim. The check is
deterministic: whitespace is normalised, nothing else is. A quote that is missing,
empty, or not found in the source text is rejected and reported, never repaired.
"""

from __future__ import annotations

import re
from typing import Any


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def quote_in_source(quote: str, source_text: str) -> bool:
    needle = normalize_space(quote)
    return bool(needle) and needle in normalize_space(source_text)


def split_source_ref(ref: str) -> tuple[str, int | None, int | None]:
    """Split 'path#L10-L12' into (path, 10, 12). Returns (path, None, None) when there is no line anchor."""
    match = re.fullmatch(r"(.+?)#L(\d+)(?:-L(\d+))?", ref.strip())
    if not match:
        return ref.strip(), None, None
    start = int(match.group(2))
    end = int(match.group(3)) if match.group(3) else start
    return match.group(1), start, end


def check_findings(
    findings: list[dict[str, Any]],
    source_text: str,
    *,
    quote_key: str = "quote",
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split findings into (accepted, rejected). Each rejected item gains a 'reason' field."""
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for finding in findings:
        quote = finding.get(quote_key)
        if not isinstance(quote, str) or not quote.strip():
            rejected.append({**finding, "reason": "missing quote"})
        elif not quote_in_source(quote, source_text):
            rejected.append({**finding, "reason": "quote not found in source"})
        else:
            accepted.append(finding)
    return accepted, rejected


def lines_missing_from_source(extracted_text: str, source_text: str) -> list[str]:
    """Return extracted, non-empty lines that do not appear verbatim in the source.

    The coordinator copies requirement lines out of the story. A paraphrased line is reported
    here so it can be fixed before the analyst sees it.
    """
    source = normalize_space(source_text)
    missing = []
    for line in extracted_text.splitlines():
        if not line.strip():
            continue
        body = re.sub(r"^\s*(?:[-*]\s+)?(?:[A-Za-z][A-Za-z0-9]{1,9}-\d+\s*[:.)-]\s*)?", "", line)
        if normalize_space(body) not in source:
            missing.append(line.strip())
    return missing
