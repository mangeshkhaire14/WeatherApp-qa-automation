---
name: phase25-pipeline
description: Procedure for the Phase 2-5 coordinator (phase25-coordinator). Runs test cases, test-case review, automation generate and automation review for one ticket, with review loops capped at 3, deterministic gates, and a human approval gate after Phase 5. Use only after Phase 0-1 has passed for the ticket.
---

# Phases 2-5 pipeline

Phases: `test-cases` (2), `test-case-review` (3), `automation-generate` (4), `automation-review` (5). Human gate after 5. Phases 6+ are out of scope.

## Step 0: Preconditions

1. Read `docs/artifacts/<TICKET>/.state/validation_phase01.json`. It must show `passed: true`. Otherwise stop and report.
2. Read `.state/pipeline_state_<TICKET>.json` and confirm the phases in this run.

## Step 1: Phase 2, test cases (ph02-test-case-author)

- Invoke `ph02-test-case-author` with the ticket ID.
- Gate: `py -m scripts.validate_phase2 <TICKET> --not-testable-demo <IDs>`. The IDs come from the confirmed decisions in state, never from memory. Must print `passed: true`.
- State: `py -m scripts.pipeline_state set --artifact-root docs/artifacts --ticket <TICKET> --phase test-cases --status completed --artifact ph01-test-case-author/ph2_test_cases.json`.

## Step 2: Phase 3, test-case review (ph03-test-case-reviewer), loop

- Round `n` = 1, then 2, 3. Invoke `ph03-test-case-reviewer` with the ticket and `n`.
- If the status is `approve` or `approve_with_concerns`, go on to the Phase 2 gate check.
- If `reject` and `n` < 3, go back to Step 1 (author fixes the cases) and re-run the loop with `n + 1`.
- At `n` = 3 the code applies the cap and reports `approve_with_concerns` with `cap_applied`. Record the cap note in state and tell the user.
- A stale review fails the Phase 2 gate (`cases_sha256` mismatch). Re-run this step after any case change.
- State: `--phase test-case-review --status completed`.

## Step 3: Phase 4, automation generate (ph04-automation-author)

- Invoke `ph04-automation-author` with the ticket and round `n`.
- Gate: `py -m scripts.check_automation --cases <ph2> --manifest <ph4 manifest> --repo-root .`. Must print `valid: true`.
- State: `--phase automation-generate --status completed`.

## Step 4: Phase 5, automation review (ph05-automation-reviewer), loop

- Round `n` = 1, 2, 3. Invoke `ph05-automation-reviewer` with the ticket and `n`.
- If `reject` and `n` < 3, return to Step 3 with the reviewer's findings, then re-run Step 4 with `n + 1`.
- At the cap, the verdict becomes `approve_with_concerns` with `cap_applied`. Record it.
- Gate: the review's `manifest_sha256` must equal the current manifest file's hash. Otherwise re-run the review.
- State: `--phase automation-review --status completed`.

## Step 5: Human approval gate

Stop. Use AskUserQuestion to show:
- the gate results for Phase 2 and Phase 4,
- the Phase 3 and Phase 5 verdicts and any cap notes,
- the open decisions (manifest `decisions_needed`, cases `decisions_needed`).

Options: Approve (continue to later phases in a later session), Request changes (name the phase), Stop.

Write the answer to `.state/gate_phase25.json` with `decision`, `decided_by: user`, and the timestamp. Do not proceed to Phase 6 in this skill. Only the user's own message approves.
