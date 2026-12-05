# WeatherApp forecast notes

Notes written by the QA team from the SUT source. Each section cites its source file and lines.

## Forecast endpoint
The forecast endpoint is GET /api/forecast/<city>. It returns HTTP 200 when the forecast status is success and HTTP 503 otherwise. (src/weather_app/app.py#L110-L132)

## Cache lifetime
The forecast cache time-to-live defaults to 10800 seconds, which is 3 hours. It is set by the FORECAST_CACHE_TTL environment variable. (src/weather_app/config.py#L38)

## Circuit breaker
The OpenWeatherMap circuit breaker opens after 5 failures and waits 60 seconds before a half-open retry. (src/weather_app/services/forecast_service.py#L41)

## Demo mode
When WEATHER_API_KEY is not set, the key defaults to DEMO_MODE and the app uses demo data. (src/weather_app/config.py#L25)

## Aggregation
The aggregation engine converts 3-hour slots into up to 5 daily summaries. (src/weather_app/services/aggregation_engine.py#L41-L43)

## Legacy weather endpoint
POST /weather calls the upstream API with a 10-second request timeout. (src/weather_app/app.py#L171)
