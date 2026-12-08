# Phase 1 Test Plan: EPMCDMETST-60427

## Meta

- Ticket: EPMCDMETST-60427, Add 5-Day Weather Forecast with Daily Min/Max and Conditions (inputs/story.md#L1)
- Ticket type: Story (ph0_classification.json, issuetype Story)
- Source used: jira-mcp story text (inputs/story.md) and the selected requirement lines (inputs/requirements.txt). The interview corrections in .state/pipeline_state_EPMCDMETST-60427.json (user_corrections) override story text where the two conflict.
- SUT: sibling repo ../WeatherAppAIDemo, read only. All SUT paths in this plan are relative to the root of that repo.
- Revision: this revision replaces the earlier draft. Demo mode only. Caching (story Scenario 5) and the error path (story Scenario 4) are reported as not tested in demo mode.
- generated: 2026-12-05 (system clock)
- Owner and sign-off: decision needed (not given in the inputs; see Open Questions)

## Scope

Test the existing feature in the SUT: the 5-day forecast served by GET /api/forecast/<city>, its demo-mode data, the forecast section in Chrome, input validation on that endpoint, and latency in demo mode. Demo mode only: mock data, no mocking of the upstream call, and no live OpenWeatherMap calls. Story Scenario 5 (caching) and Scenario 4 (error path) are NOT TESTED IN DEMO MODE and are listed below; they are not counted as passing. Units are out until decided.

- In: 5-day daily forecast from GET /api/forecast/<city> with date, day, high, low, condition and icon (SC1-2, SC1-3, AC2; src/weather_app/app.py#L110-L133)
- In: demo forecast for London, Mumbai and New York, and the generic fallback for other cities (SC2-1, SC2-2, AC5; src/weather_app/services/forecast_service.py#L66-L69 and #L144-L145)
- In: forecast section in Chrome, below current weather, one card per day, icon alt equal to the condition text, and city change (SC1-1 as the app call, SC1-3, SC6-1, AC3, AC9; src/weather_app/templates/index.html#L34 and #L78; src/weather_app/static/script.js#L98-L109)
- In: input validation on the endpoint, HTTP 400 with code INVALID_INPUT (AC8 error scenarios; src/weather_app/app.py#L114-L129). This is input validation, not the AC7 upstream-failure path.
- In: latency of the demo-mode endpoint against the 2-second target (AC10 in demo mode; src/weather_app/app.py#L110-L133)
- In, pending decision: parsing of forecast time slots into daily records (AC2, AC8; src/weather_app/services/aggregation_engine.py#L41-L52). These checks run only after the placement decision in Open Questions.
- NOT TESTED IN DEMO MODE: caching, story Scenario 5 (SC5-1, SC5-2, AC6). Demo responses return at src/weather_app/services/forecast_service.py#L66-L69, before the cache write at #L93. See Test Scenarios 13.
- NOT TESTED IN DEMO MODE: error path, story Scenario 4 (SC4-1, SC4-2, AC7). The error at src/weather_app/services/forecast_service.py#L80 is on the live branch only. See Test Scenarios 14.
- Out: live mode and any call to OpenWeatherMap (SC1-1 first line, AC10 live-mode part); interview correction. In demo mode the code path is src/weather_app/services/forecast_service.py#L67-L69.
- Out: units preference (SC3-1, SC3-2, AC4); decision needed, so no Fahrenheit or imperial tests (src/weather_app/app.py#L116-L118).
- Out: story AC1 endpoint shape (POST /forecast or a change to /weather), superseded by the existing endpoint (AC1; src/weather_app/app.py#L110).
- Out: story AC6 5-minute TTL, superseded by the app default TTL (AC6; src/weather_app/config.py#L38). Not tested in demo mode either.
- Out: story SC4-1 error wording, superseded by the app's current message "Forecast service temporarily unavailable." (SC4-1; src/weather_app/services/forecast_service.py#L80). Not tested in demo mode.

## Test Scenarios

1. Known-city demo forecast: London, Mumbai and New York each return HTTP 200 with status success and five day records (SC2-1, SC1-2, AC5; src/weather_app/app.py#L110-L133, src/weather_app/services/forecast_service.py#L66-L69 and #L144-L145, src/weather_app/services/_demo_data.py#L7, #L49, #L91).
2. Generic demo forecast: a city with no named entry, such as Paris, returns the default day list (SC2-2, AC5; src/weather_app/services/forecast_service.py#L144-L145, src/weather_app/services/_demo_data.py#L218).
3. Each day record carries date, day, high, low, condition and icon (SC1-3, AC2; src/weather_app/services/aggregation_engine.py#L45-L51, src/weather_app/services/_demo_data.py#L7-L15).
4. Daily high and low are the rounded maximum and minimum of that day's forecast time slots (AC2, AC8; src/weather_app/services/aggregation_engine.py#L69-L71). Runs only after the AC8 placement decision in Open Questions.
5. Daily condition and icon come from the most severe slot of that day (AC2, AC8; src/weather_app/services/aggregation_engine.py#L73-L87). Runs only after the AC8 placement decision in Open Questions.
6. Aggregation returns at most five days, sorted by date (SC1-2, AC2; src/weather_app/services/aggregation_engine.py#L64-L65). Runs only after the AC8 placement decision in Open Questions.
7. Icon on each card matches the condition text: the image alt equals the condition text on all five cards, and the image source uses that day's icon code (AC9 as clarified by interview; src/weather_app/static/script.js#L104-L105).
8. The forecast section sits below current weather and shows five day cards, one per day record (AC3, SC1-3; src/weather_app/templates/index.html#L34 and #L78, src/weather_app/static/script.js#L100-L101).
9. After a successful current-weather search, the page requests /api/forecast for the same city (SC1-1 as superseded to the app endpoint; src/weather_app/static/script.js#L53-L55 and #L78).
10. Changing the city replaces the forecast with the new city's day cards (SC6-1; src/weather_app/static/script.js#L98-L109). The city pair is a decision needed (Open Questions).
11. Invalid city input returns HTTP 400 with code INVALID_INPUT (AC8 error scenarios; src/weather_app/app.py#L114-L129, src/weather_app/validators/input_validator.py#L27-L30). This is input validation and does not exercise the AC7 upstream-failure path.
12. A demo-mode forecast request completes within the 2-second target (AC10 in demo mode; src/weather_app/app.py#L110-L133). The measurement point is a decision needed (Open Questions).
13. NOT TESTED IN DEMO MODE: story Scenario 5, caching (SC5-1, SC5-2, AC6). Behaviour that would be covered: a repeat request for a stored city served from cache with no second upstream call, the cache key from the city name, the app default TTL on write, and the write validation. Reason: src/weather_app/services/forecast_service.py#L66-L69 returns demo data before the cache write at #L93, so no demo response is stored and a repeat demo request cannot be a cache hit. Not counted as passing.
14. NOT TESTED IN DEMO MODE: story Scenario 4, error path (SC4-1, SC4-2, AC7). Behaviour that would be covered: the app message "Forecast service temporarily unavailable." with status error, code FORECAST_UNAVAILABLE and HTTP 503, the stale-cache fallback, and current weather staying visible in Chrome. Reason: the error at src/weather_app/services/forecast_service.py#L80 sits in the circuit-open branch (#L72-L80), which is reached only after the demo check returns at #L69. The generic error at #L83 is also on the live branch only. Not counted as passing.

## Environments

- Target: the SUT endpoint GET /api/forecast/<city> (src/weather_app/app.py#L110) and the page served at / (src/weather_app/app.py#L100-L102).
- Mode: demo mode only, with mock data and no live OpenWeatherMap calls (interview correction). The app is in demo mode when the key is absent, is DEMO_MODE, or is too short to be live (src/weather_app/services/forecast_service.py#L42-L45 and #L100-L101). Test runs set WEATHER_API_KEY and OPENWEATHER_API_KEY to DEMO_MODE (QA repo CLAUDE.md, Demo mode for tests).
- Browser: Chrome for UI tests (interview correction). Chrome version: decision needed.
- Cache backend: in-memory by default, Redis only when REDIS_URL is set (src/weather_app/config.py#L34-L37). No cache test runs in this plan, so the backend does not change this run. Backend choice for a later caching run: decision needed.
- Rate limit: the endpoint allows 10 per minute per client (src/weather_app/app.py#L111; src/weather_app/config.py#L54). Test runs must stay within it or handle it: decision needed (Open Questions).
- Owner, sign-off and run dates: decision needed.

## Test Data

- Source: synthetic mock data only. Known-city and generic forecasts come from the SUT demo data, which the SUT labels as mock data for demo mode and testing (src/weather_app/services/_demo_data.py#L1-L4).
- Parsing inputs: if Test Scenarios 4 to 6 run, they use synthetic forecast time-slot lists written for the test, shaped as the aggregation input (src/weather_app/services/aggregation_engine.py#L41-L52). No real OpenWeatherMap response is stored or fetched. No upstream payload is supplied to the endpoint, because the upstream call is not mocked (Test Scenarios 13 and 14).
- Cities: London, Mumbai and New York have named demo data (SC2-1; src/weather_app/services/_demo_data.py#L7, #L49, #L91). Paris has no named entry, so it gets the generic forecast (SC2-2; src/weather_app/services/_demo_data.py#L218). Berlin and Rome have no named entry either (SC6-1). The city pair is a decision needed.
- Invalid input: a city name containing a symbol outside the allowed set, such as "%" (the allowed set is src/weather_app/validators/input_validator.py#L10 with the check at #L27-L30; digits are allowed by the pattern, so they are not used as invalid input).
- Isolation: each test starts with a fresh app instance. The cache and rate-limit storage are process-local by default (src/weather_app/app.py#L29; src/weather_app/config.py#L55).
- Icon images: the page loads icon images from an external host (src/weather_app/static/script.js#L104). Whether they are stubbed in Chrome is a decision needed (Open Questions).
- Expected values: source is a decision needed (Open Questions).

## Test Types In Scope

- API: contract of GET /api/forecast/<city>, covering status, the JSON fields of each day record, and the HTTP 200 and 400 status codes (src/weather_app/app.py#L110-L133).
- UI: Chrome, forecast section, covering card rendering, icon alt text and city change (src/weather_app/templates/index.html#L78-L89; src/weather_app/static/script.js#L98-L109).
- Latency: measured through the API in demo mode against the 2-second target (AC10; src/weather_app/app.py#L110).
- Out of this run: live mode, caching and the error path in demo mode (Test Scenarios 13 and 14), units (Open Questions), and regression (Regression Scope).
- Placement of the AC8 parsing checks under the API or a backend layer: decision needed.

## Risk Areas

Ranked, highest first. Risks 1 and 2 are not covered by tests in this run, so their residual risk stays open.

1. Caching (highest, interview-confirmed): a stale or wrong cache hit, the TTL on write, and the cache key. Reason: AC6, SC5-1 and SC5-2. Not tested in demo mode because the cache write sits only on the live path (src/weather_app/services/forecast_service.py#L66-L69 and #L93). Residual risk: not covered by this run; acceptance is a decision needed (Open Questions).
2. Error path (highest, interview-confirmed): wrong message or status, a stale fallback that hides a real failure, and current weather hidden on failure. Reason: AC7, SC4-1 and SC4-2. Not tested in demo mode because the error is produced only in the circuit-open branch (src/weather_app/services/forecast_service.py#L72-L80). Residual risk: not covered by this run; acceptance is a decision needed (Open Questions).
3. Icon not matching the condition on a day card. Reason: AC9; the alt text comes from the condition field (src/weather_app/static/script.js#L104-L105). Covered by Test Scenario 7.
4. Demo-data mapping: named-city lookup and the generic fallback. Reason: SC2-1, SC2-2 and AC5; the lookup uses the lower-cased city (src/weather_app/services/forecast_service.py#L144-L145). Covered by Test Scenarios 1 and 2.
5. Units: not assessed, and no tests until decided. Reason: SC3-1, SC3-2 and AC4; the endpoint takes no units input (src/weather_app/app.py#L116-L118) and the upstream call is fixed to metric (src/weather_app/services/forecast_service.py#L104).

## Regression Scope

Skipped. Reason: regression scope is none, and the story is isolated (interview correction).

The forecast call follows a successful current-weather search (src/weather_app/static/script.js#L53-L55). Test Scenario 9 checks that link. No other feature is regression-tested in this plan.

## NFRs

- AC10 (Non-functional): the forecast loads within 2 seconds. Measure: 2 seconds, in demo mode only (interview correction). The live-mode part of AC10 is not tested. The measurement point (response received, or section rendered) is a decision needed (Open Questions). Checked by Test Scenario 12.

## Exit Criteria

- All tests in this plan that run pass in demo mode, with WEATHER_API_KEY and OPENWEATHER_API_KEY set to DEMO_MODE. A test that does not run is not counted as passed.
- Test Scenarios 4 to 6 and 12 run once their open decisions are made. Until then they do not run and are not counted as passed.
- The latency check (Test Scenario 12) completes within 2 seconds in demo mode.
- No call to OpenWeatherMap is made during the run.
- Test Scenarios 13 and 14 are reported as NOT TESTED IN DEMO MODE. They are not counted as passing, and this run does not satisfy AC6 or AC7.

## Open Questions

Each item below is a decision needed. No test is added for an open item until it is decided.

- Units preference (SC3-1, SC3-2, AC4): decision needed. The endpoint reads only lat and lon (src/weather_app/app.py#L116-L118), the upstream call is fixed to metric (src/weather_app/services/forecast_service.py#L104), and the low temperature has a °C label (src/weather_app/static/script.js#L107). No Fahrenheit or imperial tests until decided.
- Non-demo coverage for Test Scenarios 13 and 14: decision needed whether a later plan covers caching (AC6) and the error path (AC7) in a non-demo environment. This plan does not mock the upstream call, so neither is tested here.
- Residual risk for Risk Areas 1 and 2: decision needed on who accepts the untested caching and error-path risk, and on what evidence.
- Latency measurement point (AC10, "loads"): decision needed. Options: response received (src/weather_app/app.py#L131-L133) or section rendered (src/weather_app/static/script.js#L86 and #L114).
- City pair for city change (Test Scenario 10): decision needed. London, Mumbai and New York have named demo data (src/weather_app/services/_demo_data.py#L7, #L49, #L91). Berlin and Rome have none, so both get the generic forecast and the change cannot be seen in the content.
- Expected-value source (Test Scenarios 1 and 2): decision needed whether expected values come from the SUT demo data as shipped (src/weather_app/services/_demo_data.py#L6) or from a separate fixture.
- Placement of the AC8 parsing checks (Test Scenarios 4 to 6): decision needed whether they run through the API or in a backend layer. The interview test types are API and UI.
- Coverage level for the AC8 parsing checks: decision needed on the minimum set of parsing checks.
- Icon field (AC2 "weather icon URL"): decision needed. The endpoint returns an icon code (src/weather_app/services/aggregation_engine.py#L87; src/weather_app/services/_demo_data.py#L14) and the page builds the URL (src/weather_app/static/script.js#L104). Is the check the code plus the page URL, or should the API return a URL field?
- External icon host in Chrome: decision needed whether requests to the icon host (src/weather_app/static/script.js#L104) are stubbed. No OpenWeatherMap API call is allowed in either case.
- Chrome version: decision needed.
- Lat and lon query path (src/weather_app/app.py#L116-L117; src/weather_app/validators/input_validator.py#L34-L55): decision needed whether it is in scope.
- Per-client rate limit (src/weather_app/app.py#L111): decision needed on how test runs stay within the limit, and whether a scenario covers the limit.
- Cache settings for a later caching run: decision needed whether the FORECAST_CACHE_TTL setting is tested and which backend is used (src/weather_app/config.py#L34-L38). The forecast write passes no ttl (src/weather_app/services/forecast_service.py#L93), so the default in src/weather_app/services/cache_manager.py#L75 applies.
- Error text for a later error-path run: decision needed whether the message in the main error box (src/weather_app/static/script.js#L125-L131) is accepted, since the forecast error element (src/weather_app/templates/index.html#L88) is never filled by the script. The confirmed text is the app message "Forecast service temporarily unavailable."
- Generic upstream error for a later error-path run: decision needed whether "Unable to load forecast. Please try again later." (src/weather_app/services/forecast_service.py#L83) is in scope.
- Owner, sign-off and run dates: decision needed.

