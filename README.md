# WeatherApp QA Automation

Companion repository for the WeatherAppAIDemo QA/STLC capstone. WeatherApp is the system under test; this repository owns automation, deterministic QA tooling, and evidence. Nothing in the pipeline should edit the application source repository.

## Safety and scope

- API tests run in demo mode and replace the forecast service. They do not call the live OpenWeatherMap API.
- `.env.example` contains placeholders only. Keep real credentials out of Git and use environment variables or the approved secret store.
- Hook scripts are standalone utilities. Claude Code hook registration, template onboarding, Atlassian OAuth, and real-run evidence remain pending Claude Code setup.
- G4/G8/G9 hooks currently have unit tests but are not registered with Claude. Validate their event format and deny/allow behavior in Claude before enabling them.

## Setup

Use Python 3.12 or newer and run from this repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

By default, tests find the adjacent `WeatherAppAIDemo/src` folder. For a different checkout, set `WEATHERAPP_SRC` to the app's `src` directory. CI checks out the SUT separately and sets this variable.

```powershell
$env:WEATHER_API_KEY = "DEMO_MODE"
$env:OPENWEATHER_API_KEY = "DEMO_MODE"
python -m pytest tests -q
```

## Utilities

```powershell
python -m scripts.validate_artifact path\to\artifact.json --schema ph0
python -m scripts.loop_counter --state state\run.json --phase ph3 --max-turns 40 --max-iterations 3 --phase-token-budget 20000 --tokens-added 250
python -m scripts.cost_summary usage.jsonl --prices model-prices.json
python -m scripts.analyze_requirements story.txt
python -m scripts.check_test_plan test-plan.md
python -m scripts.build_rtm --requirements requirements.json --cases cases.json
python -m scripts.readiness_preflight --url http://127.0.0.1:5000/
python -m scripts.triage_failures failures.json --output triage.json
python -m scripts.release_readiness metrics.json
python -m evals.uc01.score --predictions predictions.json
python -m evals.uc02.score --predictions predictions.json
```

The validator implements only the JSON Schema subset listed in `qa_pipeline/schema_validation.py` and fails closed on unknown keywords. No third-party schema dependency has been added pending approval. Cost summaries require normalized usage JSONL and explicit USD-per-million-token rates; the repository does not guess model pricing or Claude telemetry fields.

## Evaluation and evidence

UC-01 and UC-02 each have five golden cases with deterministic scoring. Results are not recorded until actual model predictions are supplied. See [CLAUDE_HANDOFF.md](CLAUDE_HANDOFF.md) for the continuation guide, [ARCHITECTURE.md](ARCHITECTURE.md) for component boundaries, and [EVIDENCE.md](EVIDENCE.md) for implementation status and outstanding Claude Code proof.

The CI workflow runs API/unit tests, flake8, Bandit, and Gitleaks. Claude model roles in the plan are aliases only; exact pinned model IDs must be recorded after template onboarding confirms them.
