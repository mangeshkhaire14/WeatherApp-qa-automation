# Test Plan — WAFC-1

## Meta
- Ticket: WAFC-1 (local intake ID; no Jira issue yet)
- Ticket Type: Story
- Author: STLC Pipeline (single-agent run, manual text intake)
- Generated: 2026-12-03
- Status: DRAFT. The interview answers below are drafted from the requirements document. They need confirmation before this plan is final.
- Sources: `docs/artifacts/WAFC-1/inputs/user_story_1_requirements.md` (FR, NFR and edge-case references below use those IDs), `ph0_classification.json`, `uc01_ambiguity.json`

## Scope
In scope: the 5-day forecast feature for a searched city, as specified in FR-1 to FR-8. That covers the `GET /api/forecast/<city>` response (aggregation to daily high/low and most severe condition, demo data, error mapping, 3-hour per-city cache) and the forecast section that sits below the current weather card (date, high/low, icon, condition, loading state, error state, last-updated timestamp).

Out of scope: favourite cities (User Story 2), any change to the current-weather display beyond not breaking it, and the legacy `POST /weather` behaviour except as a regression check. Forecast length other than 5 days is not in scope.

The SUT already contains the `/api/forecast/<city>` route and `ForecastService`, so this plan tests existing behaviour against the requirements. It does not assume the feature is new.

## Test Scenarios
1. A valid city returns a five-day forecast in the documented structure (FR-1, AC 1).
2. Each day's high is the maximum and low is the minimum across all 8 three-hour intervals (FR-2, AC 2).
3. The day's condition is the most severe one, in the order thunderstorm > rain > snow > cloud > clear (FR-2).
4. Intervals that cross midnight are assigned to the correct date (edge case: midnight).
5. Partial upstream data uses the available intervals, logs a warning and does not crash (edge case: partial data).
6. A city with no forecast data returns an error and no forecast cards (edge case: no forecast data; FR-6).
7. An invalid city name is handled the same way as a city not found (edge case: invalid city).
8. Invalid or out-of-range coordinates are rejected before any upstream call (NFR-5, input validation).
9. Upstream failure or timeout shows the error message and hides the forecast section, while current weather still renders (FR-6, AC 4).
10. Demo mode returns mock data with the same structure as the live response (FR-3, AC 2).
11. A repeat request within 3 hours is served from cache, and a request after 3 hours fetches again (FR-7).
12. The cache key combines city name and coordinates, so two cities never share an entry (FR-7).
13. Searching a different city clears the cache as specified in FR-7 (behaviour pending decision, see Open Questions).
14. The loading indicator is visible while the forecast request is in flight and disappears when it completes or fails (FR-5).
15. The last-updated timestamp reads "Last updated: X minutes ago", refreshes every minute on the client without re-fetching, and uses the user's timezone (FR-8).
16. Forecast cards show the correct layout at desktop (≥1024px, all five visible), tablet (768–1023px) and mobile (<768px, horizontal scroll) widths, with no horizontal overflow in the current-weather section (FR-4, AC 3).
17. Forecast markup uses a logical heading hierarchy, icons have alt text, the timestamp is screen-reader readable, and text contrast is at least 4.5:1 (NFR-3).
18. A rapid second city search cancels the first request and does not show stale results (edge case: rapid searches).
19. An API key or other secret never appears in the forecast response or client-side code (NFR-5).
20. The legacy `POST /weather` endpoint still returns its existing response (regression).

## Environments
- Targets:
  - Local, demo mode (`WEATHER_API_KEY` and `OPENWEATHER_API_KEY` set to `DEMO_MODE`), the environment used by the existing QA suite. Upstream calls are mocked.
  - CI: GitHub Actions, with the SUT checked out at `main` (`.github/workflows/ci.yml`).
  - Live OpenWeatherMap with a real key: decision needed (see Open Questions).
- Browsers: decision needed. The requirements name only modern browsers with ES6+ (Assumption 6).
- Devices: decision needed. AC 6 requires iOS and Android verification; the device list is not defined.

## Test Data
- Source: deterministic fixtures. Mocked OpenWeatherMap 3-hour responses (8 intervals per day, including a midnight crossing and a partial-day case) and the demo dataset from `DEMO_DATA` (FR-3).
- Isolation: each test builds its own fixture and starts with an empty cache. No shared state between tests.
- Sensitive data: no real API keys, no live city data. Keys are read from environment variables only (NFR-5). Real-key runs, if approved, use a key held in a CI secret.
- Invalid and boundary inputs are included on purpose and labelled as such (empty city, out-of-range coordinates, a 3-hour cache boundary).

## Test Types In Scope
- API (pytest, mocked service): scenarios 1–3, 5–10, 12, 18–20.
- Unit (aggregation logic): scenarios 2–4.
- Cache behaviour (in-process, mocked clock): scenarios 11–13.
- UI, end-to-end (search → forecast display → error paths): scenarios 14–16, 18. Framework and whether this runs in this repo: decision needed.
- Accessibility and responsiveness: scenarios 16–17. Manual or automated: decision needed.
- Performance: NFR-1 targets. Measurement environment: decision needed.
- Security: scenario 19 (secret exposure) and NFR-5 input validation.

## Risk Areas
1. Aggregation correctness across midnight and across the time zone boundary (FR-2, edge case). Highest risk because a wrong high or low is silently wrong.
2. Error handling contradictions. FR-6 hides the forecast on failure, but NFR-2 says demo data is the fallback. The two behaviours give different results, so tests cannot be written until this is decided.
3. Cache staleness and the clear-on-search rule (FR-7). A wrong rule shows old data or drops valid cache entries.
4. Timeout value. The requirements give both 2 seconds and 5 seconds (see Open Questions).
5. Mobile layout overflow (FR-4). Easy to miss without device or viewport tests.
6. Upstream rate limits (NFR-5, dependencies). No numeric limit is given, so the throttling requirement cannot be tested yet.

## Regression Scope
- Existing QA suite in this repository: 32 tests (passing at the last local run). It covers the forecast API contract with mocked services and the legacy `POST /weather`.
- SUT existing tests, run in the `WeatherAppAIDemo` repository. Count to be confirmed when that suite is run.
- Scenario 20 (legacy `POST /weather`) is in the regression slice.

## NFRs
- Performance (NFR-1): fetch ≤ 2 s at the 95th percentile, render ≤ 500 ms, parsing ≤ 100 ms, cache hit ≤ 50 ms. Measurement method and environment: decision needed.
- Accessibility (NFR-3): semantic headings, alt text, screen-reader timestamp, contrast ≥ 4.5:1, touch targets ≥ 44 px on mobile.
- Security (NFR-5): secrets only in environment variables, no sensitive data in client code, input validated before any upstream call. Rate limiting: no numeric target yet.
- Maintainability (NFR-4): unit coverage ≥ 85% for forecast functions.
- Reliability (NFR-2): API success ≥ 95% with fallback. Conflicts with FR-6 (see Risk Areas).

## Exit Criteria
- [ ] All in-scope scenarios (1–20) are covered by an automated test, or have a recorded manual result where automation is not decided.
- [ ] Forecast unit coverage ≥ 85% (NFR-4).
- [ ] Zero open blocker defects against FR-1 to FR-8.
- [ ] The FR-6 / NFR-2 contradiction and the cache, timeout and demo-mode decisions are recorded as resolved.
- [ ] Sign-off from: decision needed (stakeholder not named in the requirements).

## Open Questions
The template's interview questions are not answered by the requirements. These are recorded as decisions needed, not assumed.

1. Scope confirmation: is 5 days the only length for this iteration (User Story 1 lists 3/5/7 as negotiable)?
2. Test types: do E2E UI tests belong in this repository, and in which framework? (The onboarding framework list has no pytest option.)
3. Environments: is a live OpenWeatherMap run required, and with which key and quota?
4. Browsers and devices: which browsers, and which iOS and Android devices (AC 6)?
5. Test data: are the mock intervals taken from a real OpenWeatherMap capture, or hand-built?
6. Preconditions: must the test run set `DEMO_MODE` globally, or per test?
7. Risk priority: is the midnight / time-zone aggregation the top priority, as proposed above?
8. Regression: is the full SUT suite required for every change, or only the forecast tests?
9. NFRs: how are the performance and accessibility targets measured, and who checks them?
10. Exit: who signs off, and what is the blocker threshold?
11. Out of scope: confirm that favourites (User Story 2) are excluded.
12. Requirement conflicts (from Phase 0, which needs your confirmation):
    - On API failure, hide the forecast (FR-6) or show demo data (NFR-2)?
    - Cache backend: in-memory for MVP, or Redis (Dependencies)?
    - Fetch timeout: 2 s or 5 s?
    - Demo-mode trigger: which variable and environment name?
    - Should a city search clear the entire cache, or only that city's entry?
    - Numeric targets for rate limiting (NFR-5) and concurrency (NFR-6)?
    - Default temperature unit (Assumption 5)?
    - Is the requirements document approved? It is currently pending stakeholder review.
