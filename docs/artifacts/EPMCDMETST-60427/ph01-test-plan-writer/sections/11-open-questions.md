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
