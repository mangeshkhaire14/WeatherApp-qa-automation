---
name: automation-review
description: Phase 5 procedure (template stlc-automation-review). Reviews Phase 4 test code for case fidelity, assertions, flakiness, isolation, demo mode and reuse, and writes findings for the code-computed verdict. Used by ph05-automation-reviewer.
---

# Automation review (Phase 5)

Read-only on the code. Write findings only.

## Checks, per file in the manifest

- Case fidelity: every step in the case is performed, and the expected result is asserted. Name the case ID.
- Assertions: a test with no assertion is at least medium.
- Hard waits or sleeps: medium. Shared mutable state between tests: high.
- Live OpenWeatherMap host or a non-demo key: critical.
- Duplicated helper that already exists in `tests/`: low.
- Unclear test title or missing case tag: low.

## Severity

- critical or high: a defect could pass unnoticed, or a rule is broken (live calls, missing assertion for a P0 case).
- medium: a flakiness or isolation risk.
- low: style or reuse.
- info: a note only.

Each finding: `{"severity", "finding", "source_refs"}`. `source_refs` must be case IDs or manifest file paths, exactly as written in the manifest.

## Output

Write `findings.json`, then run `py -m scripts.review_automation ...` as described in the agent. Do not compute the verdict yourself.
