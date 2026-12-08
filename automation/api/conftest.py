"""Shared pytest fixtures for the WeatherApp API automation. Demo mode only.

Both key variables are set to the documented demo value, never a real key. The SUT must be started in demo mode
as well; these tests cannot switch the SUT's mode. No live OpenWeatherMap call is made by these tests.
"""

from __future__ import annotations

import os
from collections.abc import Callable

import pytest
import requests

import forecast_rate

os.environ["WEATHER_API_KEY"] = "DEMO_MODE"
os.environ["OPENWEATHER_API_KEY"] = "DEMO_MODE"

BASE_URL = os.environ.get("WEATHERAPP_BASE_URL", "http://127.0.0.1:5000").rstrip("/")
CLIENT_TIMEOUT_S = 10  # client-side request timeout only; not a value from the case file


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture
def forecast_call(base_url: str) -> Callable[..., requests.Response]:
    """Send a request to /api/forecast/<path> through the shared rate gate.

    <path> is passed as already-encoded text, exactly as written in the case data (for example 'New%20York').
    """

    def _call(path: str, method: str = "GET") -> requests.Response:
        forecast_rate.acquire()
        return requests.request(method, f"{base_url}/api/forecast/{path}", timeout=CLIENT_TIMEOUT_S)

    return _call
