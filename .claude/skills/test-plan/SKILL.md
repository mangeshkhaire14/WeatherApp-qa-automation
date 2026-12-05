---
name: test-plan
description: UC-05 template and rules for writing a Phase 1 test plan section by section, following the EPAM STLC template sections. Used by the ph01-test-plan-writer subagent. Every item traces to a story ID or a SUT line; open decisions stay open.
---

# Test plan template (UC-05)

Write each section to its own file in the subagent folder, then assemble `ph1_test_plan.md` in this order. The sections below are required and must be non-empty (`qa_pipeline/requirement_quality.py` checks them).

## Sections

1. `## Meta`: ticket, ticket type, source used (Jira MCP or manual text), generation date from the system clock.
2. `## Scope`: one short paragraph, then bullets. Each bullet cites a requirement or story ID (FR-1, NFR-2, AC 3) or a SUT file and line (src/weather_app/app.py#L136).
3. `## Test Scenarios`: numbered scenarios, not test cases. Each cites an ID, a SUT line, or an edge-case name copied exactly from the story's edge-case table: `(edge case: User rapidly searches cities)`.
4. `## Environments`: targets as the story and the repo allow. This repo runs demo mode only; say so.
5. `## Test Data`: source and isolation. Synthetic or masked only.
6. `## Test Types In Scope`: list.
7. `## Risk Areas`: ranked, with a reason tied to a requirement.
8. `## Regression Scope`: a slice, or "skipped" with a reason.
9. `## NFRs`: each NFR from the story with its measure. If the story gives no measure, write "decision needed", never a default.
10. `## Exit Criteria`: measurable items only.
11. `## Open Questions`: every unresolved point. Write "decision needed" on each.

## Rules

- No number, unit or date that is not in the story or the SUT. A plan figure the checker cannot find in the sources fails the gate.
- Do not invent owners, dates, environments or sign-off names. Use "decision needed".
- Scenarios are not cases. Do not write steps or expected results.
- Check your draft with `py -m scripts.check_test_plan <plan> --source <each source file>` and fix every flagged item before you hand back.
