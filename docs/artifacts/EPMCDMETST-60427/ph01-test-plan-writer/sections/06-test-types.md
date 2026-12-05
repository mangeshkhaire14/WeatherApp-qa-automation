## Test Types In Scope

- API: contract of GET /api/forecast/<city>, covering status, the JSON fields of each day record, and the HTTP 200 and 400 status codes (src/weather_app/app.py#L110-L133).
- UI: Chrome, forecast section, covering card rendering, icon alt text and city change (src/weather_app/templates/index.html#L78-L89; src/weather_app/static/script.js#L98-L109).
- Latency: measured through the API in demo mode against the 2-second target (AC10; src/weather_app/app.py#L110).
- Out of this run: live mode, caching and the error path in demo mode (Test Scenarios 13 and 14), units (Open Questions), and regression (Regression Scope).
- Placement of the AC8 parsing checks under the API or a backend layer: decision needed.
