## Risk Areas

Ranked, highest first. Risks 1 and 2 are not covered by tests in this run, so their residual risk stays open.

1. Caching (highest, interview-confirmed): a stale or wrong cache hit, the TTL on write, and the cache key. Reason: AC6, SC5-1 and SC5-2. Not tested in demo mode because the cache write sits only on the live path (src/weather_app/services/forecast_service.py#L66-L69 and #L93). Residual risk: not covered by this run; acceptance is a decision needed (Open Questions).
2. Error path (highest, interview-confirmed): wrong message or status, a stale fallback that hides a real failure, and current weather hidden on failure. Reason: AC7, SC4-1 and SC4-2. Not tested in demo mode because the error is produced only in the circuit-open branch (src/weather_app/services/forecast_service.py#L72-L80). Residual risk: not covered by this run; acceptance is a decision needed (Open Questions).
3. Icon not matching the condition on a day card. Reason: AC9; the alt text comes from the condition field (src/weather_app/static/script.js#L104-L105). Covered by Test Scenario 7.
4. Demo-data mapping: named-city lookup and the generic fallback. Reason: SC2-1, SC2-2 and AC5; the lookup uses the lower-cased city (src/weather_app/services/forecast_service.py#L144-L145). Covered by Test Scenarios 1 and 2.
5. Units: not assessed, and no tests until decided. Reason: SC3-1, SC3-2 and AC4; the endpoint takes no units input (src/weather_app/app.py#L116-L118) and the upstream call is fixed to metric (src/weather_app/services/forecast_service.py#L104).
