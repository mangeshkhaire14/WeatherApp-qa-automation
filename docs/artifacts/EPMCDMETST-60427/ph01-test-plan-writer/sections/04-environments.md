## Environments

- Target: the SUT endpoint GET /api/forecast/<city> (src/weather_app/app.py#L110) and the page served at / (src/weather_app/app.py#L100-L102).
- Mode: demo mode only, with mock data and no live OpenWeatherMap calls (interview correction). The app is in demo mode when the key is absent, is DEMO_MODE, or is too short to be live (src/weather_app/services/forecast_service.py#L42-L45 and #L100-L101). Test runs set WEATHER_API_KEY and OPENWEATHER_API_KEY to DEMO_MODE (QA repo CLAUDE.md, Demo mode for tests).
- Browser: Chrome for UI tests (interview correction). Chrome version: decision needed.
- Cache backend: in-memory by default, Redis only when REDIS_URL is set (src/weather_app/config.py#L34-L37). No cache test runs in this plan, so the backend does not change this run. Backend choice for a later caching run: decision needed.
- Rate limit: the endpoint allows 10 per minute per client (src/weather_app/app.py#L111; src/weather_app/config.py#L54). Test runs must stay within it or handle it: decision needed (Open Questions).
- Owner, sign-off and run dates: decision needed.
