## Meta

- Ticket: WAFC-1
- Ticket type: Story (ph0_classification.json, confidence medium, source manual-text)
- Source used: manual text (inputs/user_story_1_requirements.md and inputs/requirements.txt); no Jira read
- Generated: 2026-12-04
- Status: draft. The requirements document is still pending stakeholder review (docs/artifacts/WAFC-1/inputs/user_story_1_requirements.md#L288).

## Scope

This plan covers User Story 1, Multi-Day Weather Forecast: a 5-day forecast section below the current weather card, aggregation of OpenWeatherMap 3-hour data into daily summaries, demo-mode mock data, responsive forecast cards, loading and error states, a 3-hour per-city cache and a last-updated timestamp. The in-scope requirements are FR-1 to FR-8 and NFR-1 to NFR-6. Behaviour the story leaves open is listed under Open Questions and is not treated as a fact.

- Forecast section below the current weather card when a city is searched or selected (FR-1; AC 1).
- Daily high and low over all 8 three-hour intervals, and the most severe condition per day (FR-2; AC 2).
- Forecast data from the OpenWeatherMap /forecast endpoint, exposed by the SUT route GET /api/forecast/<city> (FR-2; src/weather_app/app.py#L110-L133).
- Demo-mode mock forecast data with the same structure as the API response (FR-3; AC 2).
- Responsive forecast cards at desktop, tablet and mobile widths (FR-4; AC 3).
- Loading indicator while forecast data is fetched (FR-5; AC 4).
- Error message and hidden forecast section on API failure, with the current weather still shown (FR-6; AC 4).
- Forecast cache of 3 hours per city (FR-7; AC 5).
- Last-updated timestamp that refreshes every minute without re-fetching (FR-8; AC 5).
- Non-functional targets NFR-1 to NFR-6 (see NFRs).
- Legacy route POST /weather (src/weather_app/app.py#L136) is one of the repo's stated test targets (CLAUDE.md). The story does not say whether this feature changes it (see Open Questions).

## Test Scenarios

1. Forecast section appears below the current weather card after a city is searched or selected (FR-1; AC 1).
2. Each forecast day shows date, high temperature, low temperature, weather icon, condition and the last-updated text (FR-1 Details).
3. Daily high and low are the maximum and minimum over all 8 three-hour intervals of the day (FR-2; AC 2).
4. Daily condition is the most severe of thunderstorm, rain, snow, cloud and clear (FR-2; AC 2).
5. Data crossing midnight is included in the correct day (edge case: Midnight temperature edge).
6. Extremely hot or cold temperatures are shown as the API returns them, with no capping or rounding (edge case: Extremely hot/cold temps).
7. A day with multiple weather systems shows the most severe condition (edge case: Multiple weather systems).
8. Partial API data is used, a warning is logged and the page does not crash (edge case: API returns partial data).
9. A city with no forecast data shows an error message and hides the forecast section (edge case: City with no forecast data).
10. An invalid city name is handled the same as a city not found, with an error shown (edge case: Invalid city name; FR-6).
11. City and coordinate input is validated before any API call (NFR-5; src/weather_app/app.py#L115-L129).
12. Rapid city searches cancel the previous request, cache the new city and avoid race conditions (edge case: User rapidly searches cities).
13. A network timeout shows an error and does not hang (edge case: Network timeout (>5s)).
14. A cache expiry during viewing refreshes in the background without interrupting the user (edge case: Cache expires mid-view).
15. Leap seconds use standard timestamp handling from OpenWeatherMap (edge case: Leap second handling).
16. A loading indicator shows while the forecast is fetched and clears when the forecast is rendered or an error occurs (FR-5; story Details L68).
17. A forecast API failure shows the error message and hides the forecast section, with no partial or empty cards (FR-6; AC 4).
18. The current weather section keeps displaying when the forecast fails (FR-6; NFR-2; AC 4).
19. The forecast route returns an error for invalid input and a non-success status when the service fails (src/weather_app/app.py#L119-L133).
20. Demo mode returns and displays mock forecast data with the same structure as the API response (FR-3; AC 2).
21. A cache hit within 3 hours of the fetch is served without a new API call, and the timestamp is checked before serving (FR-7; NFR-1).
22. Clearing the cache when the user searches a different city follows FR-7, but the scope of the clear is an open decision (FR-7; see Open Questions).
23. The last-updated text is shown and updates every minute on the client without re-fetching (FR-8; AC 5).
24. Desktop (1024px and wider) shows all 5 cards without scrolling; tablet (768px to 1023px) shows 3 to 4 cards; mobile (below 768px) shows 2 cards with horizontal scrolling (FR-4; AC 3).
25. The current weather section has no horizontal overflow on mobile (FR-4; AC 3).
26. Forecast markup has heading hierarchy, icon alt text, a screen-reader-readable timestamp, contrast of at least 4.5:1 and touch targets of at least 44px high (NFR-3).
27. The forecast route is subject to the rate limit declared at src/weather_app/app.py#L111 (NFR-5).
28. API credentials come from environment variables and are not exposed in client-side code (NFR-5).
29. Legacy POST /weather behaviour with this feature is not specified by the story; the scenario is held until the decision is made (src/weather_app/app.py#L136; see Open Questions).

## Environments

- Demo mode only. Tests run against demo mode with no live OpenWeatherMap calls (CLAUDE.md, Demo mode for tests). The story says demo mode activates when the API key is not configured (docs/artifacts/WAFC-1/inputs/user_story_1_requirements.md#L49), but it does not name the variable or the environment: decision needed.
- Demo-mode key value DEMO_MODE, set in WEATHER_API_KEY and OPENWEATHER_API_KEY (CLAUDE.md, Demo mode for tests).
- Browsers: modern browsers with ES6+ support; no IE11 (user_story_1_requirements.md#L239).
- Devices: iOS and Android actual devices are named in AC 6 (user_story_1_requirements.md#L179). Which devices and OS versions: decision needed.
- Owners and sign-off for each environment: decision needed.

## Test Data

- Source: synthetic mock forecast data added to the existing DEMO_DATA dictionary (FR-3; src/weather_app/app.py#L63).
- Structure: the mock must follow the same structure as the API response (FR-3 Details; user_story_1_requirements.md#L47-L48).
- Isolation: no live OpenWeatherMap calls in tests (CLAUDE.md). Data is synthetic only; no personal data.
- Field list and shape of the mock data: decision needed (requirements.txt FR-3 open question).
- Concrete temperature and condition values for the edge-case scenarios (midnight crossing, extremes, multiple systems): decision needed. The story gives no values.

## Test Types In Scope

- Functional: forecast display, aggregation, cache and timestamp (FR-1, FR-2, FR-7, FR-8).
- API contract: GET /api/forecast/<city> responses (FR-2; src/weather_app/app.py#L110-L133).
- UI end-to-end: search, forecast display and error scenarios (AC 6).
- Responsive layout at the three width bands (FR-4; AC 3).
- Accessibility checks (NFR-3).
- Negative paths: API failure, timeout, invalid city, no data (FR-6; edge cases).
- Security checks: input validation, credentials, rate limit (NFR-5).
- Unit tests for forecast functions and integration tests for the API integration (NFR-4; AC 6).
- Performance smoke against NFR-1 targets. Load testing for NFR-6 is a decision needed.

## Risk Areas

1. Aggregation correctness: a wrong daily high, low or condition shows wrong weather to users (FR-2; AC 2).
2. Failure path conflict: FR-6 hides the forecast on failure, but NFR-2 says demo data is the fallback. Until resolved, the failure tests cannot be final (FR-6; NFR-2).
3. Cache behaviour: per-city 3-hour validity, the clear-on-search rule and race conditions on rapid searches (FR-7; edge case: User rapidly searches cities).
4. Timeout conflict: 2 seconds in the risks table and NFR-1, 5 seconds in the edge-case table (user_story_1_requirements.md#L225, #L104, #L192).
5. Demo-mode trigger differs between the story and the SUT. The SUT checks for DEMO_MODE and key length (src/weather_app/app.py#L150; src/weather_app/services/forecast_service.py#L101). Demo-mode tests depend on this (FR-3).
6. Mobile layout overflow on small screens (FR-4; AC 3; user_story_1_requirements.md#L226).

## Regression Scope

- Slice: current weather section still displays normally and has no horizontal overflow (FR-6; AC 3; AC 4).
- Slice: legacy POST /weather route (src/weather_app/app.py#L136). Included or skipped: decision needed, with the reason to be recorded.

## NFRs

- NFR-1 Performance: forecast fetch 2 seconds or less at the 95th percentile; render 500ms or less; parsing 100ms or less; cache hit 50ms or less (user_story_1_requirements.md#L104-L107). Measurement method: decision needed.
- NFR-2 Reliability: API success rate of 95% or more, with fallback to demo data (user_story_1_requirements.md#L110). The fallback conflicts with FR-6: decision needed. Forecast failure must not affect current weather (#L111). Only official OpenWeatherMap data, no interpolation (#L112).
- NFR-3 Accessibility: contrast ratio of 4.5:1 or more for text; touch targets 44px or more in height on mobile (user_story_1_requirements.md#L118-L119). Semantic markup and alt text are stated without a numeric measure: decision needed.
- NFR-4 Maintainability: unit coverage of 85% or more for forecast functions (user_story_1_requirements.md#L123).
- NFR-5 Security: API throttling has no numeric measure: decision needed. Input validation before the API call and credentials in environment variables are pass or fail checks (NFR-5; src/weather_app/app.py#L115-L118).
- NFR-6 Scalability: 500+ concurrent forecast queries are named, but the degradation threshold has no measure: decision needed.

## Exit Criteria

- Unit tests for forecast functions pass with coverage of 85% or more (NFR-4; AC 6).
- E2E tests pass for search, forecast display and error scenarios (AC 6).
- Demo-mode tests pass and show the mock forecast data (AC 6; FR-3).
- Each forecast card shows all six fields for each of the 5 days (FR-1; AC 1).
- Contrast of 4.5:1 or more and touch targets of 44px or more are verified (NFR-3).
- Each edge case in the story's table has a recorded pass or fail result (user_story_1_requirements.md#L186-L197).
- In failure tests, the current weather section still displays (FR-6; AC 4).
- Forecast fetch p95 of 2 seconds or less is verified (NFR-1), subject to the timeout decision.

## Open Questions

1. On API failure, hide the forecast section (FR-6) or show demo data (NFR-2)? Decision needed (user_story_1_requirements.md#L77, #L110).
2. Cache backend: in-memory for the MVP (Assumptions 3) or Redis (Dependencies)? Decision needed (user_story_1_requirements.md#L236, #L212).
3. Fetch timeout: 2 seconds (NFR-1, risks) or 5 seconds (edge cases)? Decision needed (user_story_1_requirements.md#L104, #L225, #L192).
4. Demo-mode trigger: which variable and which environment name? The story says "not configured or in development environment" (user_story_1_requirements.md#L49). The SUT checks at src/weather_app/app.py#L150 and src/weather_app/services/forecast_service.py#L101. Decision needed.
5. Does a city search clear the whole cache, or only that city's entry? FR-7 says per city (#L85), and the clear rule says any new city (#L88). Decision needed.
6. Which fields make up a daily summary, and how are the 3-hour entries combined? Decision needed (FR-2; requirement-review.json).
7. Which fields and shape the mock forecast data has (FR-3). Decision needed.
8. What is shown when no city is selected or when the forecast request fails (FR-1, FR-6)? Decision needed.
9. Last-updated text for less than one minute, and the format used when the timestamp is older (FR-8; #L94). Decision needed.
10. Numeric throttling limit for API calls (NFR-5, #L130). Decision needed.
11. Concurrency load test, and the degradation threshold for NFR-6 (#L134-L135). Decision needed.
12. Default temperature unit (Assumption 5, #L238). Decision needed.
13. Which iOS and Android devices are used, and whether the device check (AC 6) is automated or manual sign-off only. Decision needed (#L179).
14. Does this feature change the legacy POST /weather route (src/weather_app/app.py#L136), and is it in the regression slice? Decision needed.
15. How coordinates reach the forecast route. The SUT requires lat and lon query parameters (src/weather_app/app.py#L116-L118), while the story's cache key uses a coordinate pair (FR-7) and does not say where coordinates come from. Decision needed.
16. The story's backend checklist lists the /api/forecast/<city> route as to-do (#L248), but the SUT already defines it (src/weather_app/app.py#L110-L133). Is the checklist stale? Decision needed.
17. How "leap second handling" is tested. The story gives only the rule (edge case table). Decision needed.
18. Approval of the requirements document, which is pending stakeholder review (#L288). Decision needed.
19. Sign-off owner for this test plan. Decision needed.
