# QA/STLC Companion Architecture

## Boundary

`WeatherAppAIDemo` is the system under test (SUT). This repository owns generated pytest automation, deterministic QA utilities, local hook handlers, and pipeline evidence. It does not change application source. API tests load the adjacent SUT through `WEATHERAPP_SRC` and replace the forecast service so tests cannot call OpenWeatherMap.

## Flow

```text
Claude STLC template (installation and phase orchestration: Claude Code)
        |
        +-- JSON phase artifacts --> schemas/ --> validate_artifact.py
        |
        +-- PreToolUse events ------> write_guard.py / approval_gate.py / no_go_block.py
        |
        +-- PostToolUse events -----> trace.py --> logs/tool-trace.jsonl
        |
        +-- normalized usage ------> cost_summary.py --> logs/cost.json
        |
        +-- approved test cases ---> pytest API suite --> WeatherAppAIDemo (mocked service)
        |
        +-- scored runs ------------> evals/*/score.py, RTM, triage, release readiness
```

## Guardrails

- Hook handlers are standalone Python entry points. Claude Code hook registration and event-format validation remain a Claude Code onboarding task.
- Direct artifact writes are constrained to `docs/artifacts/<ticket>/<agent>/`; the orchestrator alone may write shared root `.state/`.
- External mutations and Git publication commands require an approval record whose ID is derived from the exact tool name and input.
- Tool traces retain metadata and input field names only, not tool arguments or returned contents.
- Readiness output reports API-key presence and demo-placeholder status, never the key value.
- RTM inferred links are reported as candidates and never count as exact coverage.
- Cost calculations require an explicit price table and normalized usage events; no rates or template telemetry format are assumed.

## Technology

- Python 3.12 in CI; runtime and development package versions are pinned in `requirements-dev.txt`.
- pytest for unit/API tests; flake8 and Bandit for quality/security gates; Gitleaks for secret scanning.
- No JSON Schema dependency is installed. `qa_pipeline/schema_validation.py` implements a deliberately limited, fail-closed subset used by the checked-in schemas. Add an approved full JSON Schema validator before introducing unsupported keywords.

## Not Yet Wired or Proven

Claude plugin installation, onboarding, hook registration, Atlassian OAuth, exported traces, approval logs from real tool calls, live cost reports, and end-to-end phase runs must be completed and evidenced from Claude Code. Model aliases and exact model IDs must be confirmed during onboarding.
