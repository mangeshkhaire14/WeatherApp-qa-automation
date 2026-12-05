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
