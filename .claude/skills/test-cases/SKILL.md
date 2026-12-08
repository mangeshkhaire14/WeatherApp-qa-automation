---
name: test-cases
description: Phase 2 procedure (template skill stlc-test-cases) for expanding the confirmed test plan into atomic, numbered test cases traced to requirement IDs. Used by the ph02-test-case-author subagent. Demo-mode limits are applied from the interview decisions.
---

# Test cases (Phase 2)

## Shape

Each case has: `id` (`<TICKET>-TC-<3 digits>`), `title` (imperative, under 80 characters), `preconditions`, `steps` (numbered from 1, each one user action, with `data` as a string or an empty string), `expected`, `priority` (P0, P1 or P2), `tags` (from: functional, api, ui, negative, performance, smoke, regression, e2e), `traceability` (requirement IDs), `reuse_decision` (`new`, since no regression suite is configured), and `status`.

## Case mix per scenario

- One happy path case.
- One or more edge cases: boundary, empty, maximum, invalid input.
- One negative case: malformed or unknown input, or a failure response.

## Rules

- Atomic: no case depends on another case's order or state.
- Observable: `expected` says what a tester can see or read from the response.
- Demo mode only: no case calls the live OpenWeatherMap API. Test data comes from the demo data the SUT returns.
- Not testable in demo mode: AC6, AC7, SC4-1, SC4-2, SC5-1, SC5-2. Their cases use `status: not_tested_demo_mode` and are not counted as passing.
- Units preference is not decided. Write no case for Fahrenheit or imperial output.
- Numbers come only from the story or the plan (for example "2 seconds" from AC10). If a number is not in the sources, do not write it; put the question in `decisions_needed`.
- Endpoint under test: `GET /api/forecast/<city>` (existing feature). Do not write cases against a `POST /forecast` route.

## Output

Write `ph2_test_cases.json` (schema `ph2`) and `ph2_test_cases.md` (a summary table, then each case) in the author's folder. Then run the checker. The checker is the authority on the JSON.
