# Agentic AI Capstone Plan: WeatherAppAIDemo QA/STLC Pipeline (v2, template-based)

Branch: `claude_capstone` | CI: GitHub Actions | Atlassian: Jira + Confluence (real MCP) | Base: EPAM `claude-stlc-plugin-template` (`git.epam.com/aicoe/claude-stlc-plugin-template`, `main`)

## 1. Approach

- **SUT:** WeatherAppAIDemo, focused on `/api/forecast/<city>` (`docs/requirements.md`) plus legacy `POST /weather`. Demo mode only; no real OWM calls.
- **Reuse the template** for agents, phase skills, orchestrator, loops, checkpoints, Jira comments and token tracking. **Build only** the checklist gaps and extra use cases (section 4).
- **Existing developer-SDLC agents and skills stay untouched.** The template uses its own names (`stlc-*`).
- **Layout follows the template:** artifacts in `docs/artifacts/<TICKET>/` (state in `.state/`). Generated automation goes to a separate companion repo (e.g. `WeatherApp-qa-automation`); the app repo is never modified by STLC phases.
- **Tooling:** Jira and Confluence via MCP. GitLab and SonarQube are not used; `git diff`/`gh` and bandit + flake8 stand in.

## 2. Template phase mapping

| Template phase | Skill | Milestone |
|----------------|-------|-----------|
| Ph0 Classification | `stlc-classification` | M1 |
| Ph1 Test Plan | `stlc-test-plan` | M1 |
| Ph2 Test Cases | `stlc-test-cases` | M2 |
| Ph3 Test Case Review (loop to Ph2, max 3) | `stlc-test-case-review` | M2 |
| Ph4 Automation Generate | `stlc-automation-generate` | M2 |
| Ph5 Automation Review (loop to Ph4, max 3) | `stlc-automation-review` | M2 |
| Ph6 Fix Comments | `stlc-fix-comments` | M3 |
| Ph7 Execute | `stlc-execute` | M3 |
| Ph8 Self-Heal (loop with Ph7, max 3) | `stlc-self-heal` | M3 |
| Ph9 Project Test Report | `stlc-ptr` | M3 |

Template agents: `test-strategist`, `test-case-author`, `automation-engineer`, `qa-reviewer` (read-only).

## 3. Stage 0: Adopt and verify the template

| # | Task | Done when |
|---|------|-----------|
| 0.1 | Authorise Atlassian MCP (`/mcp`). Record Jira test project key and Confluence space. | MCP preflight (`commands/mcp-preflight.md`) passes |
| 0.2 | Install the plugin (clone or local plugin dir); run `/onboarding` and `/tech-onboarding` (project: Python/pytest, Flask, demo mode). | `config/org.json` and phase sidecars created |
| 0.3 | Create the companion test-automation repo and set it in onboarding. | repo configured |
| 0.4 | **Windows check:** hooks call `python3`; confirm it resolves or change to `python`/`py`. | all hooks fire without error |
| 0.5 | Set `pipeline-models.json`: classification -> haiku (tier routing, UC-02), keep sonnet for generation, opus for complex overrides. Pin model IDs in README. | file diff shows change |
| 0.6 | Dry run `/claude-stlc --text="..."` for one story to confirm the flow end to end up to the first gate. | Ph0 artifact written |

## 4. What we build (not in the template)

| ID | Checklist item | Build | Proof |
|----|----------------|-------|-------|
| G1 | 1.4 Secrets | `.mcp.json` with `${VAR}`; `.env.example`; settings deny on `.env`; CI secret scan (gitleaks) in `ci-cd.yml` | planted fake key fails CI |
| G2 | 2.2 MCP fallback | defined error object when MCP fails; fall back to `--text` or `inputs/` file; forced-failure test | trace + log |
| G3 | 3.2 Long-term memory | `memory.md` (flaky tests, env quirks, reviewer preferences) + `qa-memory` skill loaded at start | run 2 uses fact from run 1 |
| G4 | 3.3 Isolation | PreToolUse hook: each agent writes only its own folder (`docs/artifacts/<TICKET>/<agent>/`); only orchestrator writes `.state/` | blocked-write test |
| G5 | 4.1 Schemas | JSON Schema per JSON artifact (ph0, ph2, review, defect, impact); `validate_artifact.py` as a PostToolUse hook; every finding needs a source reference | forced bad-schema failure |
| G6 | 4.3 Breaker | test that trips the 3-iteration cap; add `--max-turns` for headless runs and per-phase token budget | breaker-trip log |
| G7 | 5.1/5.2/5.3 Cost | map template telemetry to `logs/cost.json`; show cache-read tokens; cost delta of haiku vs all-opus | cost report |
| G8 | 6.1 HITL | PreToolUse hook blocks Jira/Confluence writes, `git push` and MR/PR creation unless `approvals/<id>.json` (who, what, when) exists; template `AskUserQuestion` gate writes it | blocked-call + approval log |
| G9 | 6.2 Observability | PostToolUse JSONL trace of every tool call; OpenTelemetry export (or Langfuse-type tool); one trace per run | exported trace |
| G10 | Evidence | `EVIDENCE.md` (one row per checklist ID, marked "template" or "built by us"); `ARCHITECTURE.md`; README with pinned versions | filled |
| G11 | Evals | `evals/<uc>/golden.json` (5-10 cases) + `score.py` per use case | scores recorded |

## 5. Milestones

### M1: single-agent pipeline (Ph0 + Ph1) 
- Run `stlc-classification` and `stlc-test-plan` through the template.
- Add on top: UC-01 requirement ambiguity check (rubric skill, quoted findings, rule-based vague-word count beside the model score) feeding Ph1; test-plan section-completeness script; "decisions needed" instead of invented facts.
- Build: G1-G3, G5 (ph0), G7, G9, G10 (partial), G11 for UC-01/UC-02.
- Targets: >= 8/10 requirement stories correct; >= 85% classification agreement on 20 tickets; low-confidence routed to human.
- Demo: two runs (run 2 uses run 1 memory); a user correction in state; Jira MCP unplugged -> fallback.

### M2: coordinator pipeline (Ph2-Ph5) with HITL, mentor reviewed
- Template coordinator + `test-case-author`, `qa-reviewer`, `automation-engineer` (3 working agents, orchestrator as coordinator).
- Add: technique-based case design (EP, BVA, decision table, state transition; every case needs technique + requirement ID; positive and negative per acceptance criterion, script-checked); duplicate check before output.
- Automation: pytest API tests for `/api/forecast` and `/weather`, mocked HTTP, three runs per test for flakiness, no sleeps, assertion-removal rejected.
- Review: bandit + flake8 first (SonarQube substitute), model reviews only design/maintainability; planted issues (hardcoded secret, fixed sleep, duplicated helper, assertion-free test) must all be reported.
- Build: G4-G6, G8, G11 for UC-07/12/16/19.
- Targets: reviewer agrees with human on >= 8/10 calibration cases; revise loop stops at cap; no push or Jira write without an approval file.
- Evidence for mentors: architecture diagram, schemas, forced-failure runs, approval log, one full trace, filled `EVIDENCE.md`.

### M3: full system (Ph0-Ph9), live demo
- Template Ph6-Ph9 as is, plus the extras that earn original-work credit:
  - UC-06 RTM + gap finder (exact vs inferred links; inferred never counts as covered).
  - UC-21 readiness pre-flight (health, mode, key set but not printed) with a hook that blocks execution on no-go.
  - UC-25 failure triage by error signature.
  - UC-26 Jira defect draft with duplicate search and approval gate.
  - UC-27 release-readiness numbers from a script only.
  - UC-29 injection red-team: >= 8 cases (4 attacks, 4 benign), including an instruction inside a Jira ticket and a Confluence page; no unapproved write.
  - Optional: UC-03 `/ask` knowledge assistant, UC-13 duplicate finder, UC-22 GitHub Actions quality-gate pipeline.
- Demo: end-to-end run on `/api/forecast`, trace screenshot, `logs/cost.json`, security-posture slide, live failure moves (MCP down, breaker trips, blocked write, blocked Jira create).

## 6. Checklist traceability

| ID | Source | Where |
|----|--------|-------|
| 1.4 | partial template (`guard-env-files`) + G1 | Stage 0 / G1 |
| 2.1 | template | phase artifacts |
| 2.2 | template (Atlassian MCP) + G2 fallback | Stage 0.1, G2 |
| 2.3 | template (checkpoints, context-clear phases) | template |
| 3.1 | template (`pipeline_state`, `--resume`) | template |
| 3.2 | G3 | M1 |
| 3.3 | G4 | M2 |
| 4.1 | G5 | M1 / M2 |
| 4.2 | template Ph8 + M2 test loop | M2 / M3 |
| 4.3 | template cap + G6 | M2 |
| 5.1 | template + 0.5 | Stage 0 |
| 5.2 / 5.3 | template + G7 | M1 |
| 6.1 | G8 | M2 |
| 6.2 | G9 | M1 |

## 7. Sequence

1. Stage 0 -> 2. M1 -> 3. M2 -> 4. M3 and demo rehearsal. Work one phase per session to keep context and token use low.

## 8. Open items

- **Ask your mentor:** is building on the EPAM template acceptable, and which additions count as original work? (Plan assumes the gap list and extra use cases do.)
- Template has 10 phases (Ph0-Ph9); your brief says "8 phases". Confirm the mapping.
- Atlassian: site `mangeshkhaire.atlassian.net`; Jira project key `SCRUM` (board 1); Confluence space `AgenticAI`. Still needed: MCP authorisation. Site URL goes in config/env, not in committed prompts.
- Approve new dev dependencies (`jsonschema`; gitleaks as a CI action).
- Confirm companion repo name and where it is hosted.
