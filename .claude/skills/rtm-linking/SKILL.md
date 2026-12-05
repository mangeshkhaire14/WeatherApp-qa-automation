---
name: rtm-linking
description: UC-06 procedure for proposing links between test cases that carry no requirement ID and the requirements they probably test. Proposed links are inferred with a confidence value and never count as coverage. Used by the ph01-rtm-linker subagent.
---

# RTM linking (UC-06)

## Rules

- Exact coverage comes only from an ID already in a test case (`requirement_ids`). You do not create exact links.
- For each case with no requirement ID, propose at most three requirement IDs it probably tests. Give each a `confidence` from 0 to 1 and a short `reason`.
- Propose a link only when the case's wording matches what the requirement says. A shared topic word (for example "forecast") is not enough.
- A low-confidence proposal (below 0.5) is fine to omit. Do not pad the output.
- Never propose a link to an ID that is not in the requirements list. The script rejects it.

## Output

A JSON array to the subagent folder, consumed by `scripts/build_rtm.py --model-links`:

```json
[{"case_id": "TC-05", "requirement_id": "FR-5", "confidence": 0.8, "reason": "loading spinner while request is pending"}]
```

The script reports the result as `inferred_only` for any requirement that has only these links. A requirement is covered only by exact links.
