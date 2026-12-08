# Run summary: EPMCDMETST-60427

- Ticket type: Story
- Current phase: fix-comments
- Updated: 2026-12-06T17:15:00Z

## Phases
- classification: completed (ph0_classification.json)
- test-plan: completed (ph1_test_plan.md)
- test-cases: completed (ph01-test-case-author/ph2_test_cases.json)
- test-case-review: completed (ph03-test-case-reviewer/review.json)
- automation-generate: completed (ph04-automation-author/ph4_automation_manifest.json)
- automation-review: completed (ph05-automation-reviewer/review.json)
- fix-comments: pending
- execute: pending
- self-heal: pending
- ptr: pending

## User corrections
- [test-plan] Scope: test the existing feature. Endpoint under test is GET /api/forecast/<city>. Story AC1 (POST /forecast or /weather) is superseded by the existing endpoint.
- [test-plan] Cache: as per the app. Forecast cache TTL is the app default (FORECAST_CACHE_TTL, 10800 s = 3 h). Story AC6 5-minute TTL is superseded.
- [test-plan] Units preference: user unsure. Keep as decision needed. Do not test Fahrenheit or imperial until decided.
- [test-plan] Error text: as per relevance. Use the text the app shows (Forecast service temporarily unavailable.) in place of the story text. Story Scenario 4 wording superseded.
- [test-plan] Latency: yes, test it. Target is the 2-second target from AC10, measured in demo mode (see live-mode answer).
- [test-plan] Live mode: not used. Demo mode only, with mock data. No live OpenWeatherMap calls.
- [test-plan] Browser: Chrome.
- [test-plan] Icons: the icon must match the condition text (AC9 check).
- [test-plan] Units preference: leave for now. Do not add any tests for units (no Fahrenheit or imperial).
- [test-plan] Latency scope: demo mode only (2-second target in demo mode).
- [test-plan] Exit criteria: all tests pass.
- [test-plan] Regression scope: none. Story is isolated.
- [test-plan] Test types: API and UI.
- [test-plan] Risk: agreed. Caching and the error path are the highest risk areas.
- [test-plan] Option B: keep demo mode only. Do not mock the upstream call. Caching (Scenario 5, AC6) and the error path (Scenario 4, AC7) are reported as NOT TESTED in demo mode, because demo mode never reaches them. They are not counted as passing. Exit criterion 'all tests pass' applies to the tests that run.
- [test-plan] Plan correction: invalid city example changed from a digit to a symbol ('%'). The validator pattern allows digits (input_validator.py#L10). Plan needs re-approval.
- [test-plan] User approved the corrected test plan (invalid city example is a symbol, not a digit).
- [test-cases] Phase 2 decision (taken on 'Continue', from the recommendations): AC8 input checks are tested through the endpoint (API level), not by calling internal code. TC-010 to TC-018 are rewritten as endpoint steps.
- [test-cases] Phase 2 decision (taken on 'Continue'): cases that cannot run in demo mode (caching and error path, TC-038 and TC-040 to TC-042) are marked not_tested_demo_mode with no runnable steps; the reason stays in the plan.
- [test-cases] Phase 2 decision (taken on 'Continue'): latency is measured when the response arrives, server side (TC-034 to TC-036).
- [test-cases] Phase 2 open: rate limit of 10 forecast requests per minute per client. Undecided; blocks running the full forecast set in one run.
- [test-cases] Phase 2 decision (user): rate limit as per app. Test runs must respect the app's limit of 10 forecast requests per minute per client (app.py around L111). Runs are paced so the forecast cases stay under that limit; no case is removed to fit it.
- [test-cases] Phase 2 answers (user): city pair for city change is London to Mumbai (both have demo data).
- [test-cases] Phase 2 answer (user): invalid city switch shows the app's error text ('Forecast service temporarily unavailable.'), not another city's forecast.
- [test-cases] Phase 2 answer (user): maximum city-name length as per the app standard (_MAX_CITY_LEN in the SUT validator). Icon check (AC2): check the icon URL.
- [test-cases] Phase 2 answer (user): absent API key (AC5) left out.
- [test-cases] Phase 2 answers (user): all other open items use the app's implemented behaviour where one exists, otherwise are left out. Expected values use the demo data as shipped. Icon-host blocking test (TC-021) left out. Units, lat/lon, sign-off owner and Chrome version left out for this run. AC8 aggregation checks stay out of the demo run. Generic upstream error uses the app text (not tested in demo mode).
- [test-cases] Phase 2 decision (user): TC-030 expects the message the page shows for an invalid city (Option A), not 'Forecast service temporarily unavailable.'

## Telemetry
- not captured: manual or subagent run, no orchestrator telemetry
