## Exit Criteria

- All tests in this plan that run pass in demo mode, with WEATHER_API_KEY and OPENWEATHER_API_KEY set to DEMO_MODE. A test that does not run is not counted as passed.
- Test Scenarios 4 to 6 and 12 run once their open decisions are made. Until then they do not run and are not counted as passed.
- The latency check (Test Scenario 12) completes within 2 seconds in demo mode.
- No call to OpenWeatherMap is made during the run.
- Test Scenarios 13 and 14 are reported as NOT TESTED IN DEMO MODE. They are not counted as passing, and this run does not satisfy AC6 or AC7.
