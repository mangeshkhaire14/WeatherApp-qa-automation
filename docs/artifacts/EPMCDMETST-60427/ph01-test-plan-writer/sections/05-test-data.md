## Test Data

- Source: synthetic mock data only. Known-city and generic forecasts come from the SUT demo data, which the SUT labels as mock data for demo mode and testing (src/weather_app/services/_demo_data.py#L1-L4).
- Parsing inputs: if Test Scenarios 4 to 6 run, they use synthetic forecast time-slot lists written for the test, shaped as the aggregation input (src/weather_app/services/aggregation_engine.py#L41-L52). No real OpenWeatherMap response is stored or fetched. No upstream payload is supplied to the endpoint, because the upstream call is not mocked (Test Scenarios 13 and 14).
- Cities: London, Mumbai and New York have named demo data (SC2-1; src/weather_app/services/_demo_data.py#L7, #L49, #L91). Paris has no named entry, so it gets the generic forecast (SC2-2; src/weather_app/services/_demo_data.py#L218). Berlin and Rome have no named entry either (SC6-1). The city pair is a decision needed.
- Invalid input: a city name containing a digit, which is outside the allowed character set (src/weather_app/validators/input_validator.py#L27-L30).
- Isolation: each test starts with a fresh app instance. The cache and rate-limit storage are process-local by default (src/weather_app/app.py#L29; src/weather_app/config.py#L55).
- Icon images: the page loads icon images from an external host (src/weather_app/static/script.js#L104). Whether they are stubbed in Chrome is a decision needed (Open Questions).
- Expected values: source is a decision needed (Open Questions).
