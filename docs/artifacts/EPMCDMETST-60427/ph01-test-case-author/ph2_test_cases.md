# Phase 2 Test Cases: EPMCDMETST-60427

- Generated: 2026-12-06. Demo mode only. No call to OpenWeatherMap.
- Source: ph1_test_plan.md, requirement-review.json, inputs/story.md, pipeline_state user_corrections, SUT files as cited.
- Revision: applies the Phase 2 answers (pipeline_state user_corrections, 2026-12-06T10:23:39Z). TC-021 removed. TC-005 and TC-006 use _MAX_CITY_LEN. TC-028 to TC-030 use London to Mumbai and the invalid-city behaviour. TC-030 expects the invalid-city message from the validator (user correction 2026-12-06T10:37:53Z). TC-001, TC-002 and TC-004 use the demo data as shipped. TC-007 checks the icon URL on the page. Units, lat and lon, sign-off owner, Chrome version, absent API key and AC8 aggregation are left out.
- Checker: valid (33 cases, 0 errors). Schema ph2: valid.
- Status counts: planned 27, blocked_decision 0, not_tested_demo_mode 6.
- A `blocked_decision` case is not run until its decision is made. A `not_tested_demo_mode` case is not counted as passing.
- Case IDs are not renumbered. TC-010 to TC-016, TC-018 (AC8 aggregation) and TC-021 are not written.

## Run Notes

1. Pacing: runs are paced so the forecast cases (every case that calls GET /api/forecast/<city>, such as TC-001, TC-007, TC-019 and TC-025) stay under 10 forecast requests per minute per client (app.py around L111; user decision, pipeline state user_corrections, 2026-12-06T09:58:29Z). No case is removed to fit the limit.
2. Chrome: no version is pinned. UI cases use the Chrome named in the interview.

## Summary

| ID | Title | Priority | Tags | Traces to | Status |
|---|---|---|---|---|---|
| EPMCDMETST-60427-TC-001 | Demo forecast returns five days for London, Mumbai and New York | P0 | api, functional, smoke | SC2-1, SC1-2, AC5 | planned |
| EPMCDMETST-60427-TC-002 | Demo forecast matches a city name given in upper case with a space | P1 | api, functional | SC2-1, AC5 | planned |
| EPMCDMETST-60427-TC-003 | Forecast endpoint rejects POST with method not allowed | P2 | api, negative | SC2-1 | planned |
| EPMCDMETST-60427-TC-004 | Generic demo forecast returns five days for a city with no named data | P0 | api, functional, smoke | SC2-2, AC5 | planned |
| EPMCDMETST-60427-TC-005 | Generic demo forecast accepts a city name at the validator length limit | P2 | api, functional | SC2-2, AC8 | planned |
| EPMCDMETST-60427-TC-006 | Forecast endpoint rejects a city name one character over the limit | P2 | api, negative | AC8 | planned |
| EPMCDMETST-60427-TC-007 | Each day record has six fields and each card shows its icon URL | P0 | api, functional, smoke, ui | SC1-3, AC2 | planned |
| EPMCDMETST-60427-TC-008 | High temperature is not lower than low temperature on every day | P1 | api, functional | AC2 | planned |
| EPMCDMETST-60427-TC-009 | Forecast endpoint returns not found for an empty city segment | P2 | api, negative | AC8 | planned |
| EPMCDMETST-60427-TC-017 | Forecast for London lists five distinct dates in ascending order | P2 | api, functional | SC1-2, AC2 | planned |
| EPMCDMETST-60427-TC-019 | Forecast card icon alt text equals the condition text | P0 | ui, functional | AC9, SC1-3 | planned |
| EPMCDMETST-60427-TC-020 | Icon alt text matches the condition on all five forecast cards | P1 | ui, functional | AC9 | planned |
| EPMCDMETST-60427-TC-022 | Forecast section shows five day cards below current weather | P0 | ui, functional, smoke | AC3 | planned |
| EPMCDMETST-60427-TC-023 | Forecast section stays hidden before any city search | P2 | ui, functional | AC3 | planned |
| EPMCDMETST-60427-TC-024 | Invalid city search hides the forecast and shows the validation message | P2 | ui, negative | AC3 | planned |
| EPMCDMETST-60427-TC-025 | Successful London search requests the forecast for London | P0 | ui, functional, smoke | SC1-1 | planned |
| EPMCDMETST-60427-TC-026 | Searching for a city makes no request to the OpenWeatherMap API | P1 | ui, functional | SC1-1 | planned |
| EPMCDMETST-60427-TC-027 | Invalid city search sends one forecast request that returns 400 | P2 | ui, negative | SC1-1 | planned |
| EPMCDMETST-60427-TC-028 | Changing the city replaces the forecast with the new city's cards | P0 | ui, functional | SC6-1 | planned |
| EPMCDMETST-60427-TC-029 | Previous city's forecast cards are removed after a city change | P1 | ui, functional | SC6-1 | planned |
| EPMCDMETST-60427-TC-030 | Switching to an invalid city does not show a different city's forecast | P2 | ui, negative | SC6-1 | planned |
| EPMCDMETST-60427-TC-031 | Allowed punctuation in a city name is accepted | P2 | api, functional | AC8 | planned |
| EPMCDMETST-60427-TC-032 | Forecast endpoint rejects a city name with a disallowed character | P1 | api, negative | AC8 | planned |
| EPMCDMETST-60427-TC-033 | Forecast endpoint rejects a city name that is only spaces | P2 | api, negative | AC8 | planned |
| EPMCDMETST-60427-TC-034 | London forecast responds within the 2 second target in demo mode | P1 | performance, functional | AC10 | planned |
| EPMCDMETST-60427-TC-035 | Generic forecast responds within the 2 second target in demo mode | P2 | performance | AC10 | planned |
| EPMCDMETST-60427-TC-036 | Invalid city request also responds within the 2 second target | P2 | performance, negative | AC10 | planned |
| EPMCDMETST-60427-TC-037 | Repeat request for a stored city is served from cache | P1 | api, functional | SC5-1, SC5-2, AC6 | not_tested_demo_mode |
| EPMCDMETST-60427-TC-038 | Cached forecast expires after the app default TTL | P2 | api, functional | AC6 | not_tested_demo_mode |
| EPMCDMETST-60427-TC-039 | Demo mode response is not stored, so a repeat request is not a cache hit | P2 | api, negative | SC5-1, AC6 | not_tested_demo_mode |
| EPMCDMETST-60427-TC-040 | Upstream failure returns the forecast unavailable message | P0 | api, negative | SC4-1, AC7 | not_tested_demo_mode |
| EPMCDMETST-60427-TC-041 | Stale cached forecast is returned when the upstream call fails | P1 | api, functional | AC7 | not_tested_demo_mode |
| EPMCDMETST-60427-TC-042 | Current weather stays visible when the forecast fails | P0 | ui, negative | SC4-2, AC7 | not_tested_demo_mode |

## Cases

### EPMCDMETST-60427-TC-001: Demo forecast returns five days for London, Mumbai and New York

- Priority: P0. Tags: api, functional, smoke. Reuse: new. Status: `planned`.
- Traceability: SC2-1, SC1-2, AC5.
- Preconditions:
  - SUT running in demo mode with WEATHER_API_KEY and OPENWEATHER_API_KEY set to DEMO_MODE (plan Environments)
  - No call to OpenWeatherMap is made during the run
- Steps:
  1. Send GET to the forecast endpoint for London (data: GET /api/forecast/London)
  2. Send GET to the forecast endpoint for Mumbai (data: GET /api/forecast/Mumbai)
  3. Send GET to the forecast endpoint for New York (data: GET /api/forecast/New%20York)
- Expected: Each response has HTTP 200 and status 'success'. 'city' is 'London', 'Mumbai' and 'New York'. Each 'forecast' list has the five day records of the demo data as shipped (services/_demo_data.py). London: 2026-08-06 Thursday high 18 low 12 Rainy 10d; 2026-08-07 Friday high 20 low 14 Cloudy 02d; 2026-08-08 Saturday high 23 low 16 Clear 01d; 2026-08-09 Sunday high 25 low 18 Clear 01d; 2026-08-10 Monday high 22 low 15 Cloudy 02d. Mumbai: 2026-08-06 Thursday high 30 low 26 Thunderstorm 11d; 2026-08-07 Friday high 29 low 25 Rain 09d; 2026-08-08 Saturday high 31 low 27 Cloudy 04d; 2026-08-09 Sunday high 32 low 28 Partly Cloudy 02d; 2026-08-10 Monday high 33 low 29 Clear 01d. New York: 2026-08-06 Thursday high 28 low 20 Clear 01d; 2026-08-07 Friday high 26 low 19 Partly Cloudy 02d; 2026-08-08 Saturday high 24 low 18 Rain 10d; 2026-08-09 Sunday high 22 low 16 Cloudy 04d; 2026-08-10 Monday high 25 low 17 Clear 01d (story SC2-1, SC1-2).

### EPMCDMETST-60427-TC-002: Demo forecast matches a city name given in upper case with a space

- Priority: P1. Tags: api, functional. Reuse: new. Status: `planned`.
- Traceability: SC2-1, AC5.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send GET to the forecast endpoint with the city name in upper case (data: GET /api/forecast/NEW%20YORK)
- Expected: HTTP 200, status 'success', and 'city' is 'New York'. The 'forecast' list has the New York demo records as shipped (services/_demo_data.py): 2026-08-06 Thursday high 28 low 20 Clear 01d; 2026-08-07 Friday high 26 low 19 Partly Cloudy 02d; 2026-08-08 Saturday high 24 low 18 Rain 10d; 2026-08-09 Sunday high 22 low 16 Cloudy 04d; 2026-08-10 Monday high 25 low 17 Clear 01d. The lookup is lower-cased by the service (forecast_service.py L144).

### EPMCDMETST-60427-TC-003: Forecast endpoint rejects POST with method not allowed

- Priority: P2. Tags: api, negative. Reuse: new. Status: `planned`.
- Traceability: SC2-1.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send POST to the forecast endpoint for London (data: POST /api/forecast/London)
- Expected: HTTP 405 (method not allowed). The endpoint accepts GET only (SUT app.py route definition).

### EPMCDMETST-60427-TC-004: Generic demo forecast returns five days for a city with no named data

- Priority: P0. Tags: api, functional, smoke. Reuse: new. Status: `planned`.
- Traceability: SC2-2, AC5.
- Preconditions:
  - Demo mode as in TC-001
  - Paris has no named entry in the demo data, so the generic forecast applies (services/_demo_data.py, __default__)
- Steps:
  1. Send GET to the forecast endpoint for Paris (data: GET /api/forecast/Paris)
- Expected: HTTP 200, status 'success', and 'city' is 'Paris'. The 'forecast' list has the generic demo records as shipped (services/_demo_data.py, __default__): 2026-08-06 Thursday high 25 low 18 Partly Cloudy 02d; 2026-08-07 Friday high 23 low 16 Cloudy 04d; 2026-08-08 Saturday high 27 low 19 Clear 01d; 2026-08-09 Sunday high 28 low 20 Clear 01d; 2026-08-10 Monday high 22 low 15 Rain 10d (story SC2-2).

### EPMCDMETST-60427-TC-005: Generic demo forecast accepts a city name at the validator length limit

- Priority: P2. Tags: api, functional. Reuse: new. Status: `planned`.
- Traceability: SC2-2, AC8. Source for the length: _MAX_CITY_LEN = 100 at ../WeatherAppAIDemo/src/weather_app/validators/input_validator.py L11.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Build a city name of 100 letters, with no spaces (data: 100 letters. Maximum is _MAX_CITY_LEN = 100 (src/weather_app/validators/input_validator.py L11))
  2. Send GET to the forecast endpoint with that city name (data: GET /api/forecast/<100 letters>)
- Expected: HTTP 200, status 'success', and 'forecast' has the generic demo records as in TC-004 (services/_demo_data.py, __default__). The name is accepted because the validator allows length up to and including 100 (input_validator.py L25).

### EPMCDMETST-60427-TC-006: Forecast endpoint rejects a city name one character over the limit

- Priority: P2. Tags: api, negative. Reuse: new. Status: `planned`.
- Traceability: AC8. Source for the length: _MAX_CITY_LEN = 100 at ../WeatherAppAIDemo/src/weather_app/validators/input_validator.py L11; the message is at L25-L26.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Build a city name of 101 letters, with no spaces (data: 101 letters. _MAX_CITY_LEN = 100 plus 1 (src/weather_app/validators/input_validator.py L11))
  2. Send GET to the forecast endpoint with that city name (data: GET /api/forecast/<101 letters>)
- Expected: HTTP 400, 'status' is 'error', 'code' is 'INVALID_INPUT', and 'message' is 'City name too long (max 100 chars).' (input_validator.py L25-L26; app.py L119-L129).

### EPMCDMETST-60427-TC-007: Each day record has six fields and each card shows its icon URL

- Priority: P0. Tags: api, functional, smoke, ui. Reuse: new. Status: `planned`.
- Traceability: SC1-3, AC2.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Send GET to the forecast endpoint for London (data: GET /api/forecast/London)
  2. Check each of the five day records for the six fields (data: date, day, high, low, condition, icon)
  3. Open the app page and search for London (data: GET /)
  4. Read the image src of each of the five forecast cards, in order (data: .forecast-card img.forecast-icon src)
- Expected: Every record has all six fields. 'date' is an ISO date (YYYY-MM-DD), 'day' is a weekday name, and 'icon' is a non-empty code (story SC1-3, AC2). On the page, each card's image src is https://openweathermap.org/img/wn/<icon>@2x.png for that day's icon, in order: 10d, 02d, 01d, 01d, 02d (London demo data as shipped; script.js L104).

### EPMCDMETST-60427-TC-008: High temperature is not lower than low temperature on every day

- Priority: P1. Tags: api, functional. Reuse: new. Status: `planned`.
- Traceability: AC2.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send GET to the forecast endpoint for Mumbai (data: GET /api/forecast/Mumbai)
  2. Compare 'high' with 'low' on each of the five day records (data: high and low fields)
- Expected: For all five records, 'high' is greater than or equal to 'low' (story AC2 daily min and max). The Mumbai demo values are 30/26, 29/25, 31/27, 32/28 and 33/29 (services/_demo_data.py).

### EPMCDMETST-60427-TC-009: Forecast endpoint returns not found for an empty city segment

- Priority: P2. Tags: api, negative. Reuse: new. Status: `planned`.
- Traceability: AC8.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send GET to the forecast endpoint with no city name (data: GET /api/forecast/)
- Expected: HTTP 404. No forecast body is returned (the route requires a city segment).

### EPMCDMETST-60427-TC-017: Forecast for London lists five distinct dates in ascending order

- Priority: P2. Tags: api, functional. Reuse: new. Status: `planned`.
- Traceability: SC1-2, AC2.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send GET to the forecast endpoint for London (data: GET /api/forecast/London)
  2. Read the 'date' of each of the five day records in list order (data: forecast list, date field)
- Expected: The 'forecast' list has five records with five distinct 'date' values in ascending order: 2026-08-06, 2026-08-07, 2026-08-08, 2026-08-09, 2026-08-10 (services/_demo_data.py; story SC1-2, AC2).

### EPMCDMETST-60427-TC-019: Forecast card icon alt text equals the condition text

- Priority: P0. Tags: ui, functional. Reuse: new. Status: `planned`.
- Traceability: AC9, SC1-3.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London (data: GET /)
  2. Inspect the first forecast card's image (data: img.forecast-icon in #forecastCards)
- Expected: The image 'alt' equals the card's condition text ('Rainy' for London 2026-08-06), and the image source uses that day's icon code with the @2x suffix (10d, so https://openweathermap.org/img/wn/10d@2x.png; story AC9; script.js L104-L105).

### EPMCDMETST-60427-TC-020: Icon alt text matches the condition on all five forecast cards

- Priority: P1. Tags: ui, functional. Reuse: new. Status: `planned`.
- Traceability: AC9.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London (data: GET /)
  2. Compare alt text and condition text on each of the five cards (data: img.forecast-icon alt, p.forecast-condition)
- Expected: On all five cards the image 'alt' equals the condition text shown on the same card: Rainy, Cloudy, Clear, Clear, Cloudy (London demo data as shipped; story AC9).

### EPMCDMETST-60427-TC-022: Forecast section shows five day cards below current weather

- Priority: P0. Tags: ui, functional, smoke. Reuse: new. Status: `planned`.
- Traceability: AC3.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London (data: GET /)
  2. Check the position of the forecast section and count its cards (data: #forecastSection, #weatherResult, .forecast-card)
- Expected: The forecast section is shown below the current weather card and contains five '.forecast-card' elements, one per day (story AC3, SC1-3).

### EPMCDMETST-60427-TC-023: Forecast section stays hidden before any city search

- Priority: P2. Tags: ui, functional. Reuse: new. Status: `planned`.
- Traceability: AC3.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page without searching (data: GET /)
  2. Check whether the forecast section is visible (data: #forecastSection class)
- Expected: The forecast section has the 'hidden' class and no forecast cards are shown.

### EPMCDMETST-60427-TC-024: Invalid city search hides the forecast and shows the validation message

- Priority: P2. Tags: ui, negative. Reuse: new. Status: `planned`.
- Traceability: AC3.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page (data: GET /)
  2. Type the city 'London%' and click Get Weather (data: London%)
  3. Check the weather card, the forecast section and the error box (data: #weatherResult, #forecastSection, #error)
- Expected: The current weather card is shown, because demo mode returns 200 for any city (SUT app.py get_demo_weather). The forecast request to /api/forecast/London%25 returns 400 INVALID_INPUT, so the forecast section is hidden, no forecast cards are shown, and the error box shows 'City name contains invalid characters. Only letters, spaces, hyphens, apostrophes, and dots are allowed.' (SUT script.js L83-L84 and L125-L131; app.py L119-L129).

### EPMCDMETST-60427-TC-025: Successful London search requests the forecast for London

- Priority: P0. Tags: ui, functional, smoke. Reuse: new. Status: `planned`.
- Traceability: SC1-1.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London (data: GET /)
  2. Observe the network requests made after the search succeeds (data: requests to /api/forecast/)
- Expected: The page requests GET /api/forecast/London once after the current-weather search succeeds (story SC1-1 as superseded by the app endpoint).

### EPMCDMETST-60427-TC-026: Searching for a city makes no request to the OpenWeatherMap API

- Priority: P1. Tags: ui, functional. Reuse: new. Status: `planned`.
- Traceability: SC1-1.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London, recording network requests (data: GET /)
  2. Filter the recorded requests to host api.openweathermap.org only (SUT forecast_service.py L20). Requests to the icon image host openweathermap.org (SUT script.js L104) are excluded from this filter (data: host api.openweathermap.org)
- Expected: No request to host api.openweathermap.org is recorded (story SC1-1 first line; the run must not call the live API).

### EPMCDMETST-60427-TC-027: Invalid city search sends one forecast request that returns 400

- Priority: P2. Tags: ui, negative. Reuse: new. Status: `planned`.
- Traceability: SC1-1.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page, recording network requests (data: GET /)
  2. Type the city 'London%' and click Get Weather (data: London%)
  3. Filter the recorded requests for the forecast endpoint and read the status of each (data: requests to /api/forecast/)
- Expected: Exactly one request to /api/forecast/London%25 is recorded, made after the /weather request returns 200. It returns HTTP 400 with code INVALID_INPUT. The page sends the forecast request even though current weather succeeded (SUT script.js L55 and L78).

### EPMCDMETST-60427-TC-028: Changing the city replaces the forecast with the new city's cards

- Priority: P0. Tags: ui, functional. Reuse: new. Status: `planned`.
- Traceability: SC6-1.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London (data: GET /)
  2. Search for the second city of the pair (data: Mumbai)
  3. Check the forecast section and the requests sent (data: forecast cards, /api/forecast/ requests)
- Expected: The forecast section updates to Mumbai's five day cards. The first card shows Thursday 2026-08-06, high 30, low 26, Thunderstorm, 11d (services/_demo_data.py), and the London cards are gone. A GET to /api/forecast/Mumbai is recorded after the search (story SC6-1; city pair from the Phase 2 answer).

### EPMCDMETST-60427-TC-029: Previous city's forecast cards are removed after a city change

- Priority: P1. Tags: ui, functional. Reuse: new. Status: `planned`.
- Traceability: SC6-1.
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London, then note the cards shown (data: GET /)
  2. Search for the second city of the pair (data: Mumbai)
  3. Count the forecast cards and compare them with the London set (data: .forecast-card, condition text)
- Expected: Exactly five cards are shown, all from Mumbai's demo data. The first card shows 'Thunderstorm' (London's first card shows 'Rainy'), so no London card is left over (story SC6-1 update; services/_demo_data.py).

### EPMCDMETST-60427-TC-030: Switching to an invalid city does not show a different city's forecast

- Priority: P2. Tags: ui, negative. Reuse: new. Status: `planned`.
- Traceability: SC6-1.
- Traceability note: expected error text from input_validator.py L28-L29 (raised), app.py L125 (returned as message), script.js L84 and L129 (shown in the error box). Not 'Forecast service temporarily unavailable.' (user correction 2026-12-06T10:37:53Z).
- Preconditions:
  - Demo mode as in TC-001
  - Chrome, as set in the interview
- Steps:
  1. Open the app page and search for London (data: GET /)
  2. Search for a city name with a disallowed character (data: London%)
  3. Check the forecast section and the error box (data: #forecastSection, .forecast-card, #error)
- Expected: The forecast section is hidden and no forecast cards are shown, so London's forecast is not shown for the invalid city. The error box shows 'City name contains invalid characters. Only letters, spaces, hyphens, apostrophes, and dots are allowed.' (input_validator.py L28-L29 raises this text; app.py L125 returns it as message; script.js L84 and L129 show it in the error box).

### EPMCDMETST-60427-TC-031: Allowed punctuation in a city name is accepted

- Priority: P2. Tags: api, functional. Reuse: new. Status: `planned`.
- Traceability: AC8.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send GET to the forecast endpoint with a city name containing an apostrophe and a dot (data: GET /api/forecast/St.%20John's)
- Expected: HTTP 200, status 'success', and five day records from the generic demo forecast (services/_demo_data.py, __default__), as in TC-004 (SUT input_validator.py allows letters, spaces, hyphens, apostrophes and dots).

### EPMCDMETST-60427-TC-032: Forecast endpoint rejects a city name with a disallowed character

- Priority: P1. Tags: api, negative. Reuse: new. Status: `planned`.
- Traceability: AC8.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send GET to the forecast endpoint with a city name containing a percent sign (data: GET /api/forecast/London%25)
- Expected: HTTP 400, 'status' is 'error', 'code' is 'INVALID_INPUT', and 'message' is 'City name contains invalid characters. Only letters, spaces, hyphens, apostrophes, and dots are allowed.' (SUT app.py L119-L129; input_validator.py L27-L30).

### EPMCDMETST-60427-TC-033: Forecast endpoint rejects a city name that is only spaces

- Priority: P2. Tags: api, negative. Reuse: new. Status: `planned`.
- Traceability: AC8.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Send GET to the forecast endpoint with a city name of spaces only (data: GET /api/forecast/<three spaces, URL-encoded>)
- Expected: HTTP 400, 'code' is 'INVALID_INPUT', and 'message' says the city name cannot be blank (input_validator.py L23-L24).

### EPMCDMETST-60427-TC-034: London forecast responds within the 2 second target in demo mode

- Priority: P1. Tags: performance, functional. Reuse: new. Status: `planned`.
- Traceability: AC10.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Record the server-side elapsed time from when the server receives the GET request to when it sends the response (London) (data: GET /api/forecast/London)
- Expected: The elapsed time is within 2 seconds, in demo mode (story AC10).

### EPMCDMETST-60427-TC-035: Generic forecast responds within the 2 second target in demo mode

- Priority: P2. Tags: performance. Reuse: new. Status: `planned`.
- Traceability: AC10.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Record the server-side elapsed time from when the server receives the GET request to when it sends the response (generic forecast) (data: GET /api/forecast/Paris)
- Expected: The elapsed time is within 2 seconds, in demo mode (story AC10).

### EPMCDMETST-60427-TC-036: Invalid city request also responds within the 2 second target

- Priority: P2. Tags: performance, negative. Reuse: new. Status: `planned`.
- Traceability: AC10.
- Preconditions:
  - Demo mode as in TC-001
- Steps:
  1. Record the server-side elapsed time from when the server receives the GET request to when it sends the response (invalid city) (data: GET /api/forecast/London%25)
- Expected: The 400 response is received within 2 seconds, in demo mode (story AC10).

### EPMCDMETST-60427-TC-037: Repeat request for a stored city is served from cache

- Priority: P1. Tags: api, functional. Reuse: new. Status: `not_tested_demo_mode`.
- Traceability: SC5-1, SC5-2, AC6.
- Preconditions:
  - Demo mode as in TC-001
  - NOT TESTED IN DEMO MODE: demo responses return before the cache write (plan Test Scenario 13)
- Steps:
  1. Not run in demo mode: demo responses return at forecast_service.py L66-L69, before the cache write at L93, so no entry is stored to hit.
- Expected: Not counted as passing. Not run in demo mode, so this run gives no result for SC5-1, SC5-2 or AC6. Backend question: DN-05.

### EPMCDMETST-60427-TC-038: Cached forecast expires after the app default TTL

- Priority: P2. Tags: api, functional. Reuse: new. Status: `not_tested_demo_mode`.
- Traceability: AC6.
- Preconditions:
  - NOT TESTED IN DEMO MODE: a cache entry is written only on the live branch (plan Test Scenario 13)
  - TTL is the app default FORECAST_CACHE_TTL, not the 5 minute value in AC6, which is superseded (user correction)
- Steps:
  1. Not run in demo mode: a cache entry is written only at forecast_service.py L93, after the demo branch returns at L66-L69, so there is no entry to expire. The TTL is the app default (config.py L38).
- Expected: Not counted as passing. Not run in demo mode, so this run gives no result for AC6.

### EPMCDMETST-60427-TC-039: Demo mode response is not stored, so a repeat request is not a cache hit

- Priority: P2. Tags: api, negative. Reuse: new. Status: `not_tested_demo_mode`.
- Traceability: SC5-1, AC6.
- Preconditions:
  - Demo mode as in TC-001
  - NOT TESTED IN DEMO MODE: same reason as TC-037
- Steps:
  1. Not run in demo mode: demo responses return at forecast_service.py L66-L69, before the cache write at L93, so a repeat request cannot be a cache hit in this run.
- Expected: Not counted as passing. Not run in demo mode, so this run gives no result for SC5-1 or AC6.

### EPMCDMETST-60427-TC-040: Upstream failure returns the forecast unavailable message

- Priority: P0. Tags: api, negative. Reuse: new. Status: `not_tested_demo_mode`.
- Traceability: SC4-1, AC7.
- Preconditions:
  - NOT TESTED IN DEMO MODE: the error is produced only on the live branch (plan Test Scenario 14)
  - Failure method for a later non-demo run is undecided (DN-03)
- Steps:
  1. Not run in demo mode: the 'Forecast service temporarily unavailable.' error is produced only in the circuit-open branch (forecast_service.py L72-L80), which is reached only after the demo branch returns at L66-L69.
- Expected: Not counted as passing. Not run in demo mode, so this run gives no result for SC4-1 or AC7. Error box question: DN-04.

### EPMCDMETST-60427-TC-041: Stale cached forecast is returned when the upstream call fails

- Priority: P1. Tags: api, functional. Reuse: new. Status: `not_tested_demo_mode`.
- Traceability: AC7.
- Preconditions:
  - NOT TESTED IN DEMO MODE: the stale fallback is on the live branch only (plan Test Scenario 14)
  - Failure method for a later non-demo run is undecided (DN-03)
- Steps:
  1. Not run in demo mode: the stale fallback sits in the circuit-open branch (forecast_service.py L72-L80), which is reached only after the demo branch returns at L66-L69.
- Expected: Not counted as passing. Not run in demo mode, so this run gives no result for AC7.

### EPMCDMETST-60427-TC-042: Current weather stays visible when the forecast fails

- Priority: P0. Tags: ui, negative. Reuse: new. Status: `not_tested_demo_mode`.
- Traceability: SC4-2, AC7.
- Preconditions:
  - Chrome, as set in the interview
  - NOT TESTED IN DEMO MODE: the failure is produced only on the live branch (plan Test Scenario 14)
  - Failure method for a later non-demo run is undecided (DN-03)
- Steps:
  1. Not run in demo mode: the forecast failure is produced only in the circuit-open branch (forecast_service.py L72-L80), which is reached only after the demo branch returns at L66-L69.
- Expected: Not counted as passing. Not run in demo mode, so this run gives no result for SC4-2 or AC7.

## Decisions Needed

1. DN-01: AC1 is superseded by the approved test plan (user correction 2026-12-05T16:19:16Z: the endpoint under test is GET /api/forecast/<city>). No case traces to it. Listed so the checker accepts it as uncovered; no action is open.
2. DN-02: SC3-1, SC3-2, AC4: units preference not decided (user correction 2026-12-05T16:39:00Z, 'leave for now'). No Fahrenheit or imperial case is written, and these IDs are not traced.
3. DN-03: SC4-1, SC4-2, AC7: the method to produce an upstream failure in a later non-demo run is undecided. TC-040 to TC-042 are not_tested_demo_mode and have no runnable steps in this run.
4. DN-04: TC-040 to TC-042: for a later error-path run, decide whether the main error box (script.js L125-L131) is the element to check, since the forecast error element (index.html L88) is never filled by the script. The confirmed text is 'Forecast service temporarily unavailable.' (forecast_service.py L80). Generic upstream error is out of scope for this run.
5. DN-05: TC-037 to TC-039: for a later caching run, decide which cache backend is used (config.py L34-L37). The TTL is the app default FORECAST_CACHE_TTL (config.py L38, user correction 2026-12-05T16:19:16Z), so it is not an open question. The forecast write passes no ttl (forecast_service.py L93).
