"""UC-03: grounded knowledge search and citation checks.

Documents are split into heading sections. The search ranks sections by keyword overlap
so the knowledge subagent reads only the top sections. An answer is accepted only when
every citation names an existing document and section and quotes text found in it.
An answer with no valid citation is rejected. "not_found" is accepted only with no claims.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from qa_pipeline.grounding import normalize_space, quote_in_source

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "do", "does", "for", "from", "how", "in", "is", "it",
    "of", "on", "or", "the", "to", "what", "when", "where", "which", "who", "why", "with", "should", "we",
}
DOC_SUFFIXES = {".md", ".txt"}


@dataclass
class Section:
    heading: str
    start_line: int
    end_line: int
    text: str


@dataclass
class Document:
    doc_id: str
    title: str
    sections: list[Section] = field(default_factory=list)


def _tokens(text: str) -> set[str]:
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP_WORDS and len(word) > 1}


def split_sections(lines: list[str]) -> list[Section]:
    sections: list[Section] = []
    current_heading = "(preamble)"
    current_start = 1
    buffer: list[str] = []

    def flush(end_line: int) -> None:
        text = "\n".join(buffer).strip()
        if text:
            sections.append(Section(current_heading, current_start, end_line, text))

    for number, line in enumerate(lines, start=1):
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if match:
            flush(number - 1)
            current_heading = match.group(1).strip()
            current_start = number
            buffer = [line]
        else:
            buffer.append(line)
    flush(len(lines))
    return sections


def load_corpus(roots: list[tuple[str, Path]]) -> list[Document]:
    """Read every .md/.txt file under each (label, folder). doc_id is '<label>/<relative posix path>'."""
    documents: list[Document] = []
    for label, folder in roots:
        if not folder.is_dir():
            raise ValueError(f"knowledge root not found: {label}")
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in DOC_SUFFIXES:
                continue
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            title = next((re.sub(r"^#+\s*", "", line).strip() for line in lines if line.startswith("# ")), path.stem)
            doc_id = f"{label}/{path.relative_to(folder).as_posix()}"
            documents.append(Document(doc_id, title, split_sections(lines)))
    return documents


def index_summary(documents: list[Document]) -> dict[str, Any]:
    """Titles and section headings only. Full text is read on demand, not stored in the index."""
    return {
        "documents": [
            {
                "doc_id": doc.doc_id,
                "title": doc.title,
                "sections": [
                    {"heading": s.heading, "start_line": s.start_line, "end_line": s.end_line}
                    for s in doc.sections
                ],
            }
            for doc in documents
        ]
    }


def search(documents: list[Document], question: str, top_k: int = 5) -> list[dict[str, Any]]:
    query = _tokens(question)
    if not query:
        return []
    hits: list[dict[str, Any]] = []
    for doc in documents:
        for section in doc.sections:
            section_tokens = _tokens(section.heading + " " + section.text)
            overlap = query & section_tokens
            if not overlap:
                continue
            score = round(len(overlap) / len(query), 4)
            hits.append(
                {
                    "doc_id": doc.doc_id,
                    "heading": section.heading,
                    "start_line": section.start_line,
                    "end_line": section.end_line,
                    "score": score,
                    "matched_terms": sorted(overlap),
                }
            )
    hits.sort(key=lambda hit: (-hit["score"], hit["doc_id"], hit["start_line"]))
    return hits[:top_k]


def check_answer(answer: dict[str, Any], documents: list[Document]) -> dict[str, Any]:
    """Validate one answer. Returns status 'answered', 'not_found', or 'rejected' with reasons."""
    by_id = {doc.doc_id: doc for doc in documents}
    citations = answer.get("citations", []) or []
    status = answer.get("status", "")
    rejected: list[dict[str, Any]] = []
    accepted: list[dict[str, Any]] = []

    for citation in citations:
        doc = by_id.get(citation.get("doc_id", ""))
        if doc is None:
            rejected.append({"citation": citation, "reason": "unknown document"})
            continue
        section = next((s for s in doc.sections if s.heading == citation.get("heading")), None)
        if section is None:
            rejected.append({"citation": citation, "reason": "heading not found in document"})
            continue
        if not quote_in_source(str(citation.get("quote", "")), section.text):
            rejected.append({"citation": citation, "reason": "quote not found in section"})
            continue
        accepted.append(citation)

    if status == "not_found":
        valid = not citations and not normalize_space(str(answer.get("answer", "")))
        result_status = "not_found" if valid else "rejected"
        reason = "" if valid else "not_found must have no citations and no answer text"
    elif status == "answered":
        if not citations:
            result_status, reason = "rejected", "answer has no citations"
        elif rejected:
            result_status, reason = "rejected", "one or more citations are invalid"
        else:
            result_status, reason = "answered", ""
    else:
        result_status, reason = "rejected", f"unknown status {status!r}"

    return {
        "question_id": str(answer.get("question_id", "")),
        "status": result_status,
        "reason": reason,
        "accepted_citations": accepted,
        "rejected_citations": rejected,
    }
