"""Check app reachability and demo-mode readiness without printing API keys."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

import requests

from qa_pipeline.readiness import make_readiness_report


def _get_status(url: str, timeout: float) -> tuple[int | None, str | None]:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None, "invalid_url"
    try:
        response = requests.get(url, timeout=timeout, allow_redirects=False)
        return response.status_code, None
    except requests.RequestException:
        return None, "unreachable"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=os.environ.get("WEATHERAPP_HEALTH_URL", "http://127.0.0.1:5000/"))
    parser.add_argument("--mode", default=os.environ.get("WEATHER_APP_MODE", "demo"))
    parser.add_argument("--timeout", type=float, default=3.0)
    parser.add_argument("--output", type=Path, default=Path("state/readiness.json"))
    args = parser.parse_args()

    status, health_error = _get_status(args.url, args.timeout)
    api_key = os.environ.get("OPENWEATHER_API_KEY", "")
    legacy_api_key = os.environ.get("WEATHER_API_KEY", "")
    report = make_readiness_report(
        http_status=status,
        mode=args.mode,
        api_key=api_key,
        other_api_keys=(legacy_api_key,),
        health_error=health_error,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["go"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
