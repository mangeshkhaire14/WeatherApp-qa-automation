"""UC-03: knowledge index, section search, and citation check.

Subcommands:
  index   --root LABEL=PATH [...] --output index.json
  search  --root LABEL=PATH [...] --question "..." [--top-k 5]
  check   --root LABEL=PATH [...] --answer answer.json
Each --root maps a short label to a folder. Document IDs look like LABEL/relative/path.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qa_pipeline.knowledge import check_answer, index_summary, load_corpus, search


def _roots(values: list[str]) -> list[tuple[str, Path]]:
    roots = []
    for value in values:
        label, _, path = value.partition("=")
        if not label or not path:
            raise ValueError(f"--root must look like LABEL=PATH, got {value!r}")
        roots.append((label, Path(path)))
    return roots


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("index", "search", "check"):
        p = sub.add_parser(name)
        p.add_argument("--root", action="append", required=True)
    sub.choices["index"].add_argument("--output", type=Path, required=True)
    sub.choices["search"].add_argument("--question", required=True)
    sub.choices["search"].add_argument("--top-k", type=int, default=5)
    sub.choices["check"].add_argument("--answer", type=Path, required=True)
    args = parser.parse_args()

    try:
        corpus = load_corpus(_roots(args.root))
    except (ValueError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2

    if args.command == "index":
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(index_summary(corpus), indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"ok": True, "documents": len(corpus), "output": args.output.as_posix()}, indent=2))
        return 0
    if args.command == "search":
        print(json.dumps({"hits": search(corpus, args.question, args.top_k)}, indent=2))
        return 0
    result = check_answer(json.loads(args.answer.read_text(encoding="utf-8")), corpus)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("answered", "not_found") else 1


if __name__ == "__main__":
    raise SystemExit(main())
