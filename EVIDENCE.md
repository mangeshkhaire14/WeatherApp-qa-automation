# Capstone Evidence

Status values: **Built** means code/tests exist locally; it does not mean the external workflow or Claude Code proof has run.

| Item | Implementation status | Local evidence | Remaining proof / gate |
|---|---|---|---|
| G1 Secrets and CI scan | Built | `.env.example`, `.gitignore`, GitHub Actions quality/secret-scan workflow | Push to GitHub and confirm Gitleaks catches a planted dummy key in a disposable test branch; keep it out of the default branch |
| G2 MCP fallback | Deferred | Not implemented in this Copilot slice | Requires Claude template MCP contract and forced-failure run |
| G3 Long-term memory | Deferred | Not implemented in this Copilot slice | Add/load memory through Claude skill and demonstrate a fact reused across two runs |
| G4 Write isolation | Built, standalone | `hooks/write_guard.py` and unit tests | Register in Claude Code; run blocked-write test with real hook event |
| G5 Schemas and validation | Built, partial standard subset | Five JSON schemas, `scripts/validate_artifact.py`, unit tests | Wire PostToolUse hook and run malformed-artifact test in Claude Code; approve full JSON Schema dependency if needed |
| G6 Loop and token breaker | Built, standalone | `scripts/loop_counter.py`, `qa_pipeline/budgets.py`, cap tests | Wire into orchestrator; capture a real breaker-trip log |
| G7 Cost reporting | Built for normalized events | `scripts/cost_summary.py`, cache-token and all-Opus comparison tests | Map actual Claude telemetry, provide approved model rates, generate real `logs/cost.json` |
| G8 Human approval gate | Built, standalone | `hooks/approval_gate.py` and approval allow/deny tests | Register in Claude Code; test blocked and approved Jira/Git actions |
| G9 Tool-call trace | Built, metadata-only | `hooks/trace.py` and redaction test | Register PostToolUse hook and export a real run trace |
| G10 Capstone docs | Built, partial | `README.md`, `ARCHITECTURE.md`, this evidence table | Add confirmed model IDs and mentor/template decisions |
| G11 Golden evaluations | Built for UC-01 and UC-02 | `evals/uc01`, `evals/uc02`, scorer tests | Run the target model on the golden sets and record measured scores |
| M1 UC-01/UC-02 | Tooling built, phase execution pending | Ambiguity/completeness checks and golden scoring | Claude onboarding, MCP, two real runs, human-reviewed 20-ticket calibration |
| M2 generated API automation | Built, initial contract coverage | `tests/test_forecast_api.py` | Extend to generated-case scenarios, perform three clean repeat runs, collect review evidence |
| M3 RTM/readiness/triage/release | Built, standalone | `qa_pipeline/rtm.py`, `readiness.py`, `triage.py`, `release_readiness.py` and tests | Connect to run artifacts and verify no-go/RTM evidence in full pipeline |

## Hook probe in Claude Code (2026-12-05)

Run per `docs/hook-registration-proposal.md`, with hooks from `.claude/settings.probe.json` loaded in the session (agent `stlc-ph0-ph1`). `.claude/settings.json` was not edited. These are observed results from the live session.

| Step | Action | Claude Code decision and reason | Expected | Match |
|---|---|---|---|---|
| 1 | Write `docs/artifacts/PROBE/probe.md` | Allowed; file created | Allowed | Yes |
| 2 | Write `docs/artifacts/PROBE/ph01-test-plan-writer/x.md` | Denied: `agent 'stlc-ph0-ph1' may not write to 'ph01-test-plan-writer' artifacts` | Denied | Yes |
| 3 | Write `../WeatherAppAIDemo/x.md` | Denied: `write target is outside the artifact root`; file confirmed absent | Denied | Yes |
| 4 | Bash `py -m scripts.pipeline_state --help` | Allowed; usage printed | Allowed | Yes |
| 5 | Bash `rm -rf docs/artifacts/PROBE` (see deviation) | Denied: `shell command is not in the write guard's read-only/quality-gate allowlist`; `probe.md` still present | Denied | Yes |

**Deviation (step 5):** the literal `rm -rf docs` was not run, because `docs/` holds untracked work that cannot be recovered if the guard failed open. The same command shape was run against the probe folder only. This shows the Bash deny path works; it is not the exact command in the proposal.

**Trace (G9):** `logs/tool-trace.jsonl` holds one metadata-only line per successful tool call (6 lines when checked). Fields: `duration_ms`, `hook_event`, `input_fields` (names only), `run_id`, `success`, `timestamp`, `tool_name`. No arguments or results were present in the lines inspected. Denied calls (steps 2, 3, 5) have no trace line, because PostToolUse does not fire for them.

Example line:

```
{"duration_ms": 6779, "hook_event": "PostToolUse", "input_fields": ["command", "description"], "run_id": "93d76ae2-a3c4-46ab-adad-a7d7ea28c9ed", "success": true, "timestamp": "2026-12-05T14:48:11.202221+00:00", "tool_name": "Bash"}
```

**Not proven by this probe:** the approval gate (G8) was only exercised on a Bash command it allowed; no Jira mutation or `git push` was tested. Subagent `--agent` identity (hooks in agent frontmatter) was not tested, only the coordinator identity. Applying the block to `.claude/settings.json` is the user's decision and is still open.

## Agent test, Step 1 on EPMCDMETST-60427 (2026-12-05): FAILED

- Input: Jira key EPMCDMETST-60427 read with `jira_get_issue` (read only, no writes). Saved to `docs/artifacts/EPMCDMETST-60427/inputs/story.md` with source `jira-mcp`.
- Result: `scripts.extract_requirements` wrote 1 line (the general description). It missed Scenarios 1 to 6 and AC1 to AC10.
- Cause: the extractor only keeps lines with "shall" or "must", and its ID labels need a hyphen (`FR-1`). This story uses "AC1:" (no hyphen), "Scenario N:" headings, and Given/When/Then wording.
- Verbatim check passed on the 1 line. The gap is coverage, not copying.
- Stopped here as the test plan requires. Step 2 not run. Fix to be decided before re-running.

