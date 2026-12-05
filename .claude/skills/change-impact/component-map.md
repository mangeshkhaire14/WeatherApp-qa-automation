# Component map: WeatherAppAIDemo

Paths are relative to the SUT repository root, the same form `git diff --name-only` prints.
This map was written by the QA team from file names and the SUT layout. Review it before
trusting the test links. Each row is one component. The `Tests` column lists test files that
should be rerun when the component changes; it is an inferred link, not coverage.

| Component | Paths | Features | Tests |
|---|---|---|---|
| current_weather_routes | src/weather_app/app.py | current weather search, legacy POST /weather | tests/test_weather_app.py, tests/test_comprehensive.py |
| forecast_service | src/weather_app/services/forecast_service.py, src/weather_app/services/aggregation_engine.py | 5-day forecast aggregation, forecast API | tests/test_unit_integration.py, tests/test_comprehensive.py |
| forecast_cache | src/weather_app/services/cache_manager.py | forecast 3-hour cache | tests/test_unit_integration.py |
| upstream_resilience | src/weather_app/services/circuit_breaker.py | upstream failure handling, circuit breaker | tests/test_unit_integration.py |
| demo_data | src/weather_app/services/_demo_data.py | demo mode data | tests/test_unit_integration.py, tests/test_weather_app.py |
| input_validation | src/weather_app/validators/input_validator.py | city and coordinate validation | tests/test_unit_integration.py |
| web_ui | src/weather_app/templates/index.html, src/weather_app/static/script.js, src/weather_app/static/style.css | forecast cards, loading, timestamp, responsive layout | tests/test_e2e.py |
| config_and_logging | src/weather_app/config.py, src/weather_app/logging_config.py | environment configuration, logging | tests/test_comprehensive.py |
| deployment_tooling | local_deploy.py, local_fast_deploy.py, local_health_check.py, safe_app_manager.py, run.py, app.py | local run and deploy scripts | tests/test_e2e.py |
