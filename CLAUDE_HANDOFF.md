# Claude Code Handoff: WeatherApp QA/STLC Capstone

This document is the continuation point for Claude Code. The Copilot implementation is in this repository; the WeatherApp application repository remains the system under test (SUT) and must not be modified by STLC phases.

## Repository Boundary

- QA automation repository: `WeatherApp-qa-automation` (this repository, a sibling of `WeatherAppAIDemo`).
- SUT repository: `WeatherAppAIDemo`; target APIs are `GET /api/forecast/<city>` and legacy `POST /weather`.
- The API tests locate `WeatherAppAIDemo/src` beside this repo by default. Override with `WEATHERAPP_SRC` if checked out elsewhere.
- `.github/workflows/ci.yml` checks out `mangeshkhaire14/WeatherAppAIDemo` at `main` into `sut/`. Update this only if the canonical SUT repository/ref changes.
- Generated tests, schemas, hooks, and evidence belong here, not in the application repo.

## What Copilot Implemented

| Capstone item | Code and behavior | Current status |
|---|---|---|
| G1 secrets / CI | `.env.example`, `.gitignore`, `.github/workflows/ci.yml`; pytest runs three times, plus test-quality, flake8, Bandit, and Gitleaks steps | Workflow authored, not yet run on GitHub |
| G4 write isolation | `hooks/write_guard.py`; each agent is restricted to `docs/artifacts/<ticket>/<agent>/`; only `STLC_AGENT=orchestrator` may write root `.state/`; unrecognized Bash commands are denied | Standalone and unit-tested; not registered with Claude |
| G5 artifact schemas | `schemas/ph0.schema.json`, `ph2.schema.json`, `review.schema.json`, `defect.schema.json`, `impact.schema.json`; `scripts/validate_artifact.py` | Validator is stdlib-only, supports a limited schema subset, and rejects unsupported keywords |
| G6 loop/token budgets | `qa_pipeline/budgets.py`, `scripts/loop_counter.py`; persist turn, per-phase iteration, and token counts; refuse an increment exceeding any configured budget | Standalone and unit-tested; not connected to the orchestrator |
| G7 cost summary | `qa_pipeline/costs.py`, `scripts/cost_summary.py`; sums input/output/cache-read tokens, computes cost with supplied rates, and compares actual model mix with an all-Opus estimate | Requires normalized Claude usage events and an approved price table |
| G8 approval gate | `hooks/approval_gate.py`; gates Jira/Confluence mutation tools and `git push`/PR/MR publication commands against `approvals/<action-id>.json` | Standalone and unit-tested; approval file format not yet exercised by a Claude hook |
| G9 trace | `hooks/trace.py`; appends metadata-only JSONL records: run, event, tool name, input field names, success, duration; does not store arguments or results | Standalone and unit-tested; no real trace/export yet |
| G10 docs | `README.md`, `ARCHITECTURE.md`, `EVIDENCE.md`, `.env.example` | Present; model IDs and mentor decisions remain open |
| G11 evals | Five golden cases and scorers for UC-01 ambiguity and UC-02 classification/routing | Scorers are tested; no model predictions or benchmark score is claimed |
| M1 quality checks | `qa_pipeline/requirement_quality.py`, `scripts/analyze_requirements.py`, `scripts/check_test_plan.py` | Deterministic ambiguity word-count and required test-plan section checks exist; Claude rubric skill is not authored here |
| M2 API tests | `tests/test_forecast_api.py`; mocks `get_forecast_service`; validates success, invalid city/coordinates, 503 mapping, and legacy demo weather | Initial contract coverage; no live OpenWeatherMap call |
| M3 utilities | `qa_pipeline/rtm.py`, `readiness.py`, `triage.py`, `release_readiness.py` and matching scripts | Standalone; RTM inferred links never count as exact coverage |

G2 MCP fallback and G3 long-term memory were not part of this Copilot implementation slice. No Claude agent/skill files, Claude settings, `hooks.json`, or `.mcp.json` have been created here.

## Local Setup and Verification

Windows Python 3 is available through the `py` launcher. The `python3` command resolves to a Microsoft Store alias on the implementation machine and does not run. From this repo root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:WEATHER_API_KEY = "DEMO_MODE"
$env:OPENWEATHER_API_KEY = "DEMO_MODE"
python -m pytest tests -q
python -m scripts.check_test_quality tests
python -m flake8 qa_pipeline hooks scripts evals tests --count --max-line-length=127
python -m bandit -r qa_pipeline hooks scripts evals -ll
```

Latest local verification: 32 tests passed, the test-quality gate passed, flake8 returned 0 findings, and Bandit returned no issues. These results are local; GitHub Actions and Gitleaks have not run yet.

The API fixture forces both weather-key variables to `DEMO_MODE` before importing the SUT. Forecast service access is replaced by a fake response in route tests. The API tests therefore do not depend on network access or real weather credentials.

## Important Interfaces

### Schema validator

Run as a module from the repository root:

```powershell
python -m scripts.validate_artifact path\to\artifact.json --schema ph0
```

The supported keywords and types are defined in `qa_pipeline/schema_validation.py`. This is not a complete JSON Schema 2020-12 implementation. Unknown keywords fail validation deliberately. Do not add schema features such as `format`, `oneOf`, or `$ref` until the project approves and installs a full validator, then replace or extend the subset with tests.

### Loop counter

```powershell
python -m scripts.loop_counter --state .state\pipeline.json --phase ph3 --max-turns 40 --max-iterations 3 --phase-token-budget 20000 --tokens-added 250
```

Exit code `0` means the increment was accepted and persisted. Exit code `1` means a limit blocked the increment and the state file was left unchanged. Exit code `2` means invalid input/state. The caller must invoke it before the work it is meant to guard. Current code increments a phase iteration once per call; Claude orchestration must define when one call corresponds to one loop iteration/turn.

### Cost input

`cost_summary` expects normalized JSONL records with `model`, `input_tokens`, `output_tokens`, and optional `cache_read_input_tokens`. Its `--prices` JSON is keyed by model name and requires USD per million for all three fields, for example:

```json
{
  "haiku": {"input_tokens": 1.0, "output_tokens": 2.0, "cache_read_input_tokens": 0.1},
  "opus": {"input_tokens": 10.0, "output_tokens": 20.0, "cache_read_input_tokens": 1.0}
}
```

Those values are illustrative only, not current Claude prices. Obtain approved rates and map actual template telemetry before producing cost claims. If rates are absent/incomplete, estimated costs remain `null`.

### Hook contracts

The handlers read one JSON event from stdin. Pre-tool handlers return Claude-style permission decisions; `trace.py` returns a continuation result and appends JSONL. Environment variables:

- Write guard: `STLC_AGENT`, `STLC_ARTIFACT_ROOT` (default `docs/artifacts`).
- Approval gate: `STLC_APPROVALS_DIR` (default `approvals`). Approval JSON requires non-empty `who`, exact `what`, and timezone-aware ISO `when`; optional `id` must match the filename/action. Confirm this contract and improve Jira/Confluence action descriptions if richer approval text is needed.
- No-go blocker: `STLC_READINESS_FILE` (default `state/readiness.json`); execution is allowed only when JSON contains `{"go": true}`.
- Trace: `STLC_TRACE_FILE` (default `logs/tool-trace.jsonl`), `STLC_RUN_ID` fallback when the event has no session ID.

Do not treat passing unit tests as proof that Claude Code accepts these event/response shapes. Hook names, event fields, matchers, exit behavior, and permission-output format must be verified against the installed Claude template/version before registration. Preserve the fail-closed behavior for guarded actions.

### M3 input shapes

- RTM: requirements array entries use `requirement_id` and `text`; case entries use `case_id`, optional `requirement_id` or `requirement_ids`, and optional title/summary/steps/expected result. Exact links set `covered`; inferred candidates do not.
- Readiness: `python -m scripts.readiness_preflight` checks an HTTP(S) URL and requires the `demo` mode plus no live weather key. It checks both `OPENWEATHER_API_KEY` and `WEATHER_API_KEY`; output records key presence/status only, never values.
- Triage: accepts a JSON array/object or JSONL events with `case_id`, `error_type`/`type`, and `message`/`error`; signatures redact common secret values, IDs, paths, and numbers.
- Release readiness: accepts explicit machine-generated metrics JSON. Default gates are tests passing, coverage >=85%, classification accuracy >=0.85, ambiguity accuracy >=0.8, zero schema failures, and zero security findings. These thresholds need mentor approval before being treated as release policy.

## Claude Code Continuation Checklist

1. Confirm with the mentor that the EPAM template and this split-repository approach are acceptable. Confirm the phase-count discrepancy (the plan maps Ph0-Ph9, while the brief mentions eight phases).
2. Authorize Atlassian MCP and verify the configured Jira project and Confluence space. Do not place site URLs, tokens, or credentials in committed files.
3. Install the existing STLC template and run its onboarding/tech-onboarding. Point its automation output to this repo. Do not copy template wiring into this repo until its install conventions and version are confirmed.
4. Check whether the installed template writes `docs/artifacts/<ticket>/` and `.state/` relative to this repository. Align paths before registering `write_guard.py`; the current standalone guard expects artifact root plus `<ticket>/<agent>/`, and shared root `.state/`.
5. Verify the actual Claude hook event/output format. Register G4/G8/G9 and G5 validation only after a harmless probe, then run blocked-write, unapproved-write, malformed-schema, and trace-redaction checks through real Claude hooks.
6. Add Claude-owned G2 MCP fallback and G3 memory skill. Demonstrate fallback with MCP unavailable and memory reuse across two runs.
7. Connect `loop_counter.py` to the orchestrator and test the three-iteration cap plus `--max-turns` and token-budget behavior.
8. Inspect the template's real token telemetry. Normalize it to the cost input contract, confirm model IDs and approved pricing, then create `logs/cost.json` from an actual run.
9. Run `/claude-stlc --text="..."` through the first gate, complete Ph0/Ph1, and retain actual artifacts/logs as evidence. Run UC-01/UC-02 golden evaluations against the chosen model; do not substitute hand-written predictions for model results.
10. Run the GitHub workflow after the remote repo is created and pushed. Verify Gitleaks with a disposable fake credential in a temporary branch, remove it before merge, and confirm the SUT checkout path/ref.
11. Update `EVIDENCE.md` only with observed proof. Then continue M2/M3 and resolve the remaining acceptance criteria in `docs/capstone-plan.md` in the WeatherApp workspace.

## Open Decisions / Limitations

- Companion repo is local-only so far: no GitHub remote, push, or hosted workflow run.
- Full JSON Schema dependency approval is pending.
- Exact Claude model IDs, prices, template telemetry mapping, hook schema compatibility, Jira/Confluence authorization, and mentor approval are pending.
- The current `write_guard.py` is a policy hook, not an operating-system sandbox. Claude hook registration must cover every tool capable of writes, and the behavior must be tested with actual tool definitions.
- The current hook tests establish local handler behavior only. Real Claude-generated traces, approval logs, cost reports, and end-to-end artifacts are still required.

## Resume Point (2026-12-03)

- Branch `claude_capstone` pushed to `origin` (from `main` @ 70f14cf). Phase 0 and Phase 1 work is **uncommitted**.
- Template cloned at `../claude-stlc-plugin-template` (commit 7bbc141). Stage 0 not done: `/mcp` Atlassian auth, plugin install, `/onboarding`, `/tech-onboarding`, Windows `python3` fix (0.4), model pins (0.5).
- Phase 0 and Phase 1 drafted manually for story WAFC-1 in `docs/artifacts/WAFC-1/`. Not a plugin run.
  - `ph0_classification.json`: Story, medium confidence. Awaiting user confirmation.
  - `ph1_test_plan.md`: 20 scenarios. Open Questions await the user's interview answers and the FR-6 vs NFR-2 decision.
- Schema and tooling changes: `schemas/ph0.schema.json` now uses template shape; `REQUIRED_PLAN_SECTIONS` uses template Phase 1 headings. pytest 33 passed.
- Next: user confirms Phase 0; user answers Phase 1 questions; then finalize plan, commit, and proceed to Stage 0 when the interactive steps are available.
- Added root `CLAUDE.md` and `.claude/settings.json` (deny `.env`, deny edits/writes to `../WeatherAppAIDemo/**`). Deny-rule syntax for `../` paths is unverified. `.claude/settings.json` still contains a no-op line `Read(./.env.example.local)` that should be removed (the removal edit was denied; user to decide).
- Stage 0 still pending. Plugin install per template README is unverified: try `/plugin marketplace add https://git.epam.com/aicoe/claude-stlc-plugin-template.git` first, else load the local clone at `../claude-stlc-plugin-template`.

## Status (2026-12-04, supersedes the resume point above where they differ)

Built, tested locally (86 tests, flake8 0, bandit clean):
- Phase 0/1 coordinator agent `classify-and-plan` and its skill. Subagents for UC-01 to UC-06 are defined under `.claude/agents/ph01-*.md`.
- Deterministic layer: verbatim checks, classification and risk rules, test-plan checker, RTM, change impact, state, Phase 0/1 gate.
- Requirement extraction from any story layout: `qa_pipeline/extract_requirements.py` and `scripts/extract_requirements.py`.
- Hooks `write_guard`, `approval_gate`, `trace`, with `write_guard --agent <name>` for hardcoded agent identity. Simulated handler checks pass; the live probe has not run.
- Probe config `.claude/settings.probe.json`, loaded only with `claude --settings .claude/settings.probe.json`. The project `.claude/settings.json` is unchanged.

Not yet verified:
- The live hook event format and the `--settings` flag behaviour in Claude Code (the probe checks both).
- The coordinator and subagents run end to end as registered agents. Only a general-purpose stand-in has run the test-plan step.
- A second story, to check the pipeline is not tuned to WAFC-1.

Decisions still open:
- WAFC-1 Phase 0 confirmation (the state file shows "classification completed" before the user confirmed it; to be confirmed during the end-to-end test).
- Risk escalation on WAFC-1 from the "credential" keyword (kept high pending review).
- Whether open questions alone flag a requirement for decision (currently yes).

Next: run the probe (`docs/hook-registration-proposal.md`), then test the agent one step at a time (`docs/agent-test-plan.md`). Nothing is committed or pushed.

## Current status and next steps (Phases 2-5 build)

- Tests: 139 pass; flake8 and bandit clean. Nothing committed.
- Phase 0/1: gate passed for EPMCDMETST-60427.
- Phase 2: gate built (`qa_pipeline/phase2_gate.py`, `scripts/validate_phase2.py`) and passes. Phase 3 review was re-bound to the current cases hash but its findings predate the last fixes; re-review is pending a decision.
- Phase 4 author (`ph04-automation-author`): API tests in `automation/api/tests/<TICKET>/` (pytest); UI tests in `automation/ui/tests/<TICKET>/` (Playwright TypeScript, Chrome channel). Shared code in `automation/ui/` (package, config, pages, fixtures, utils) and `automation/api/conftest.py`.
- Phase 5 reviewer (`ph05-automation-reviewer`) and coordinator (`phase25-coordinator`, human gate after Phase 5) are built. Nothing run on a ticket yet.
- Write guard allows `ph04-automation-author` to write under `automation/api` and `automation/ui`. Per-agent registration still pending the identity probe.
- Not yet run: `npm install` in `automation/ui`; any Playwright run; any Phase 4/5 run.

Next steps, in order:
1. Decide EPMCDMETST-60427 Phase 3: re-review (iteration 4) or accept current approve_with_concerns.
2. Run `npm install` in `automation/ui` and confirm the Playwright config loads.
3. With user approval, run `phase25-coordinator` on EPMCDMETST-60427.
4. Resolve open decisions: units preference, non-demo failure method, error box element, generic upstream error text, cache backend and TTL, Chrome version pin, sign-off owner for untested caching and error risk.
5. Plugin install (`claude-stlc-plugin-template`) is left alone for now.

Do not commit `logs/tool-trace.jsonl` or `docs/artifacts/PROBE/`.

## Resume point (EPMCDMETST-60427, Phases 2-5)

- Implementation of Phases 2-5 is done. Gates pass: Phase 2 (33 cases), Phase 3 iteration 5 (approve_with_concerns, cap applied), Phase 4 check valid, Phase 5 round 4 (approve_with_concerns, manifest hash bound).
- TC-034 to TC-036 (AC10 latency) stay planned; their code is commented out and listed under `deferred` in the manifest (DN-A).
- TC-023 now locates the forecast section by `#forecastSection`. Not yet verified in a browser.
- Not done: no pytest or Playwright run against the app; TypeScript typecheck not re-run after the latest edits.
- Human gate is not recorded. Do not write `.state/gate_phase25.json` until the user decides.
- The state file's current phase reads `fix-comments` (auto-advanced by the tool; Phase 6 is out of scope).
- Next: run the tests against the app in demo mode (pytest in `automation/api`, Playwright in `automation/ui`), then the human gate decision.
