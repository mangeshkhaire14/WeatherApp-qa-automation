# Agent test plan: Phase 0 and Phase 1, one step at a time

Run these in order. Stop at the first failure, record it in `EVIDENCE.md`, and report it. Do not fix a hook or agent in the same run as the test that found the problem.

Each step has a pass condition. A step passes only when every condition is met.

## Step 0: Hook probe

Follow `docs/hook-registration-proposal.md`, run with `claude --settings .claude/settings.probe.json`.

Pass: all five probe results match, and the trace file holds metadata-only lines.

If the probe passes, apply the hook block to `.claude/settings.json` and remove `.claude/settings.probe.json`. Do this as a separate commit-free change, with the probe output saved to `EVIDENCE.md`.

## Step 1: Coordinator on a known story (WAFC-1)

Input: the Jira key `WAFC-1`. If Jira says "not found", use the pasted text in `docs/artifacts/WAFC-1/inputs/user_story_1_requirements.md` and record the source as `manual-text`.

Pass:
- `docs/artifacts/WAFC-1/inputs/story.md` exists and records its source.
- `scripts.extract_requirements` writes `inputs/requirements.txt` with 9 lines (FR-1 to FR-8 and NFR-3), and `verify_extraction` reports verbatim.
- The state file exists and was initialised once (not re-initialised).

## Step 2: Phase 0 classification (UC-02)

Input: the story from Step 1.

Pass:
- `ph01-ticket-classifier` runs as a registered subagent and writes only to `docs/artifacts/WAFC-1/ph01-ticket-classifier/`.
- `scripts.validate_artifact` passes on the classification and on `ph0_classification.json`.
- The coordinator asks the user to confirm the type and classification in plain chat. The run waits for the answer.

## Step 3: Requirement review (UC-01)

Input: `inputs/requirements.txt`.

Pass:
- `ph01-requirement-analyst` runs as a registered subagent and writes only to its own folder.
- No rejected findings, or each rejection is reported.
- `requirement-review.json` validates against its schema.

## Step 4: Interview

Input: the user's answers in plain chat.

Pass: each correction is recorded with `scripts.pipeline_state correct`, and the summary lists the user's corrections.

## Step 5: Test plan (UC-05)

Input: the Step 1 to Step 4 outputs.

Pass:
- `ph01-test-plan-writer` runs as a registered subagent and writes only to its own folder.
- `scripts.check_test_plan` reports `complete: true`, with no unsourced numbers, dates or items.
- The plan is copied to the ticket top level only after the check passes, and the copy is made by the coordinator.

## Step 6: Gate

Run `py -m scripts.validate_phase01 WAFC-1`.

Pass: exit 0, and `.state/validation_phase01.json` records each file as valid.

## Step 7: State

Pass: the state shows `test-plan` as `awaiting_confirmation` and `classification` as `completed` only if the user confirmed Phase 0 in Step 2. The summary file lists both.

## Not part of this plan

- UC-06 (traceability): needs test cases, which Phase 1 does not produce.
- UC-04 (change impact): needs a change range in the SUT.
- UC-03 (knowledge questions): ad hoc, outside the ticket run.
- A second story: run after this plan passes, to check the pipeline is not tuned to WAFC-1.
