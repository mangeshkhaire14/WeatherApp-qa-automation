"""Locate the adjacent WeatherApp SUT source tree for isolated API tests."""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

import pytest

QA_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SUT_SRC = QA_ROOT.parent / "WeatherAppAIDemo" / "src"
SUT_SRC = Path(os.environ.get("WEATHERAPP_SRC", DEFAULT_SUT_SRC)).resolve()
if not SUT_SRC.is_dir():
    raise RuntimeError(f"WeatherApp source directory not found: {SUT_SRC}; set WEATHERAPP_SRC")
if str(SUT_SRC) not in sys.path:
    sys.path.insert(0, str(SUT_SRC))
os.environ["WEATHER_API_KEY"] = "DEMO_MODE"
os.environ["OPENWEATHER_API_KEY"] = "DEMO_MODE"


@pytest.fixture
def weather_module():
    return importlib.import_module("weather_app.app")


@pytest.fixture
def weather_client(weather_module):
    weather_module.app.config.update(TESTING=True)
    weather_module.limiter.enabled = False
    with weather_module.app.test_client() as client:
        yield client
    weather_module.limiter.enabled = True
