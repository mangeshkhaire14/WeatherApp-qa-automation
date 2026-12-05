"""Extract requirement lines from a story, copied verbatim, for the UC-01 analyst.

Rules, applied in order, so any story layout works:
- A section starts at a heading. A section that has an ID label (for example '### FR-1: Title',
  '- NFR-2: ...', '**FR-3** - ...') yields one requirement: the first line with 'shall' or
  'must' in that section, prefixed with the ID. Other modal lines in that section are details.
- A section with no ID label yields each line that has 'shall' or 'must', without an ID
  (the analyst numbers it REQ-<n>). Lines are kept whole, never split into sentences.

Every output line is a verbatim copy of the source, with whitespace normalised. The ID label is
added in front. scripts.verify_extraction is the authority that checks the copy.
"""

from __future__ import annotations

import re

ID_LABEL = re.compile(
    r"^\s*(?:[-*]\s+)?(?:#+\s*)?\**\s*(?P<id>[A-Za-z][A-Za-z0-9]{1,9}-\d+)\s*\**\s*[:.)\-–]\s*\**\s*(?P<rest>.*?)\s*$"
)
MODAL = re.compile(r"\b(?:shall|must)\b", re.IGNORECASE)
BULLET = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+")
HEADING = re.compile(r"^\s*#")


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("**", "")).strip()


def extract(text: str) -> list[str]:
    """Return requirement lines in document order."""
    out: list[str] = []
    section: list[str] = []
    section_id: str | None = None
    section_has_id = False

    def close() -> None:
        nonlocal section, section_id, section_has_id
        if section_has_id:
            if section_id is not None and section:
                out.append(f"{section_id}: {section[0]}")
        else:
            out.extend(section)
        section, section_id, section_has_id = [], None, False

    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("```"):
            continue
        if HEADING.match(raw):
            close()
        label = ID_LABEL.match(raw)
        if label:
            if not section_has_id:
                out.extend(section)  # bare lines before this section's first ID are requirements
                section = []
            section_has_id = True
            section_id = label.group("id").upper()
            rest = _clean(label.group("rest"))
            if rest and MODAL.search(rest):
                section.append(rest)
            continue
        body = _clean(BULLET.sub("", raw, count=1))
        if body and MODAL.search(body) and not body.endswith(":"):  # "must be true:" introduces a list
            section.append(body)
    close()
    return _dedupe(out)


def _dedupe(lines: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for line in lines:
        if line not in seen:
            seen.add(line)
            result.append(line)
    return result
