---
name: classify-and-plan
description: Procedure for the coordinator of STLC Phase 0 and Phase 1 for one Jira ticket. Covers intake, classification (UC-02), requirement review (UC-01), the interview, test plan (UC-05), traceability (UC-06), change impact (UC-04) when a range is given, the gate, and state. Use only when the user asks to run Phase 0 or Phase 1 for a ticket.
---

# STLC Phase 0 + Phase 1 (coordinator procedure)

Role and tool limits are in `.claude/agents/classify-and-plan.md`. This file is the procedure. Paths are relative to the QA repository root.

## Step 1: Intake

1. Call `mcp__claude_ai_EPAM_Jira__jira_get_issue` with `issue_key=<TICKET>`, `fields=*all`, `include=comments`.
2. If Jira returns "not found" or an access error, stop Jira access and report the exact error. Ask the user for pasted story text or a corrected key. Do not guess a story from a file name.
3. Save the story text to `docs/artifacts/<TICKET>/inputs/story.md` with `source` recorded as `jira-mcp` or `manual-text`.
4. Create state once, after the type is confirmed in Step 2.4, with the full phase set for that type: `py -m scripts.pipeline_state init --artifact-root docs/artifacts --ticket <TICKET> --ticket-type <Type> --phase-set <comma-separated phases>`. The phases come from the template config (step 2.1), not from memory.

## Step 2: Classify the ticket (Phase 0)

1. Apply the template rules in order (template skill `stlc-classification`): Epic if `issuetype` is Epic; then Hotfix (priority Highest or labels `hotfix`/`prod-down`); then Bug if `issuetype` is Bug; otherwise Story. The phase set is `phase_sets[<type>].phases` in `../claude-stlc-plugin-template/config/jira_execution_phases.json`. If that file is missing, ask the user; do not copy a phase set from memory.
   - For an Epic, collect the child story IDs from the Jira epic links into `epic_children`, and ask the user to confirm the list before any child is run.
2. Run `ph01-ticket-classifier` (UC-02) on the story text. Keep its `classification.json` as `docs/artifacts/<TICKET>/classification.json` after the gate passes.
3. Write `docs/artifacts/<TICKET>/ph0_classification.json` yourself (schema `ph0`), with the template fields: `ticket`, `ticket_type`, `confidence` (high, medium or low, from UC-02), `rationale` (for example `issuetype=Story; no hotfix labels; standard priority`), `phase_set`, `epic_children`, `source`, `summary`, `description`. Every finding cites its source (a Jira field or `inputs/story.md#Lnn`).
4. Confirm with `AskUserQuestion` (the template's Phase 0 choice), with these options: `Confirm <type>` (recommended, first), `Override → Story`, `Override → Bug`, `Override → Hotfix`. Show the UC-02 result beside it. If the user overrides, re-resolve the phase set and record it with `py -m scripts.pipeline_state correct`.
5. Validate: `py -m scripts.validate_artifact docs/artifacts/<TICKET>/ph0_classification.json --schema ph0`.

## Step 3: Requirement review (UC-01)

1. Run `ph01-requirement-analyst` on `docs/artifacts/<TICKET>/inputs/story.md`. It selects the requirement lines from the story (requirements, acceptance criteria, scenario expectations, NFRs), writes them verbatim to its own `selected_requirements.txt`, then judges them and writes `requirement-review.json` in its own folder.
2. Check the selection against the story: `py -m scripts.verify_extraction --extracted docs/artifacts/<TICKET>/ph01-requirement-analyst/selected_requirements.txt --source docs/artifacts/<TICKET>/inputs/story.md`. If it reports any line, the review is invalid: re-run the analyst. Do not edit its lines yourself.
3. Once the check passes, copy `selected_requirements.txt` to `docs/artifacts/<TICKET>/inputs/requirements.txt` and `requirement-review.json` to `docs/artifacts/<TICKET>/requirement-review.json`. The copies are part of the gate.
4. `scripts.extract_requirements` is a deterministic first pass for stories that use "shall" or "must" with ID labels. It does not cover acceptance criteria or Given/When/Then scenarios, so do not rely on it for those.

## Step 4: Interview (Phase 1)

Run the interview in plain chat (template skill `stlc-test-plan`). Do not use `AskUserQuestion` here: it returns empty answers inside a skill. Ask 8 to 12 of these questions, adapted to the ticket, one at a time or in short groups, and follow up when an answer is vague:

1. Scope: which candidate test areas are in scope for this iteration? Anything missing?
2. Test types: which apply (functional E2E, API, integration, accessibility, performance, security, visual)?
3. Environments: which targets? This repo runs demo mode only, so say that rather than assume.
4. Browsers and devices: which, beyond the org default?
5. Test data: real fixtures, masked snapshot, factory-built, or per-test isolation?
6. Preconditions: setup every test in the story needs?
7. Risk areas: which part is riskiest?
8. Regression scope: a slice, or isolated enough to skip?
9. NFRs: performance, accessibility level, security, i18n?
10. Exit criteria: what counts as done?
11. Out of scope: anything explicitly not tested this iteration?
12. Open questions: anything the team should decide?

Skip any question the story already answers, and record the story line that answers it. Summarise the answers in 5 to 8 bullets and ask the user to confirm. Record every correction with `py -m scripts.pipeline_state correct`. Unanswered points go to Open Questions as "decision needed", never to a default.

## Step 5: Test plan (UC-05)

1. Run `ph01-test-plan-writer` for the ticket. Its draft lives in its own folder.
2. Copy the draft to `docs/artifacts/<TICKET>/ph1_test_plan.md` only after its own check passes.

## Step 6: Traceability (UC-06) and change impact (UC-04)

- UC-06 runs only when test cases exist (`docs/artifacts/<TICKET>/cases.json`). There are none in Phase 1, so mark it "skipped: no test cases yet" in the report. When they exist: run `ph01-rtm-linker`, then `py -m scripts.build_rtm --requirements <file> --cases <file> --model-links <file> --output docs/artifacts/<TICKET>/rtm.json --csv docs/artifacts/<TICKET>/rtm.csv`.
- UC-04 runs only when the user gives a base and head ref in the SUT. Otherwise mark it "skipped: no change range given".

## Step 7: Gate and state

1. `py -m scripts.validate_phase01 <TICKET>`. Exit 0 means the gate passed. The result is written to `.state/validation_phase01.json`.
2. If it passed: `py -m scripts.pipeline_state set --artifact-root docs/artifacts --ticket <TICKET> --phase test-plan --status awaiting_confirmation --artifact ph1_test_plan.md`. Mark classification completed once the user confirms it.
3. If it failed: set the phase to `blocked`, report each failing check, and stop.

## Step 8: Hand off

Report with the output format in the agent file. Then stop. Phase 2 starts only after the user approves it.
