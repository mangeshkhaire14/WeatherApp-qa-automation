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
