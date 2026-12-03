"""Readiness report shaping with key-presence only; never return credential values."""

from __future__ import annotations

from typing import Any

DEMO_KEY_VALUES = {"", "demo_mode", "demo_key_for_testing"}


def make_readiness_report(
    *,
    http_status: int | None,
    mode: str,
    api_key: str | None,
    other_api_keys: tuple[str | None, ...] = (),
    health_error: str | None = None,
) -> dict[str, Any]:
    keys = [key.strip() for key in (api_key, *other_api_keys) if key and key.strip()]
    demo_key = all(key.lower() in DEMO_KEY_VALUES for key in keys)
    if not keys:
        demo_key = True
    reasons = []
    if http_status is None or not 200 <= http_status < 300:
        reasons.append("application_health_check_failed")
    if mode.strip().lower() != "demo":
        reasons.append("run_mode_is_not_demo")
    if not demo_key:
        reasons.append("live_weather_api_key_is_configured")
    report = {
        "go": not reasons,
        "mode": mode.strip().lower(),
        "health_status": http_status,
        "api_key_set": bool(keys),
        "api_key_is_demo_placeholder": demo_key,
        "reasons": reasons,
    }
    if health_error:
        report["health_error"] = health_error
    return report
