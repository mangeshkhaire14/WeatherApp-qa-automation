"""API checks for GET /api/forecast/<city> in demo mode: the demo records as shipped.

Expected values are copied from the Phase 2 case file, which cites src/weather_app/services/_demo_data.py.
Each test carries its case ID in a comment.
"""

from __future__ import annotations

LONDON = [
    {"date": "2026-08-06", "day": "Thursday", "high": 18, "low": 12, "condition": "Rainy", "icon": "10d"},
    {"date": "2026-08-07", "day": "Friday", "high": 20, "low": 14, "condition": "Cloudy", "icon": "02d"},
    {"date": "2026-08-08", "day": "Saturday", "high": 23, "low": 16, "condition": "Clear", "icon": "01d"},
    {"date": "2026-08-09", "day": "Sunday", "high": 25, "low": 18, "condition": "Clear", "icon": "01d"},
    {"date": "2026-08-10", "day": "Monday", "high": 22, "low": 15, "condition": "Cloudy", "icon": "02d"},
]
MUMBAI = [
    {"date": "2026-08-06", "day": "Thursday", "high": 30, "low": 26, "condition": "Thunderstorm", "icon": "11d"},
    {"date": "2026-08-07", "day": "Friday", "high": 29, "low": 25, "condition": "Rain", "icon": "09d"},
    {"date": "2026-08-08", "day": "Saturday", "high": 31, "low": 27, "condition": "Cloudy", "icon": "04d"},
    {"date": "2026-08-09", "day": "Sunday", "high": 32, "low": 28, "condition": "Partly Cloudy", "icon": "02d"},
    {"date": "2026-08-10", "day": "Monday", "high": 33, "low": 29, "condition": "Clear", "icon": "01d"},
]
NEW_YORK = [
    {"date": "2026-08-06", "day": "Thursday", "high": 28, "low": 20, "condition": "Clear", "icon": "01d"},
    {"date": "2026-08-07", "day": "Friday", "high": 26, "low": 19, "condition": "Partly Cloudy", "icon": "02d"},
    {"date": "2026-08-08", "day": "Saturday", "high": 24, "low": 18, "condition": "Rain", "icon": "10d"},
    {"date": "2026-08-09", "day": "Sunday", "high": 22, "low": 16, "condition": "Cloudy", "icon": "04d"},
    {"date": "2026-08-10", "day": "Monday", "high": 25, "low": 17, "condition": "Clear", "icon": "01d"},
]
# Generic entry (__default__) used for cities with no named data, such as Paris.
GENERIC = [
    {"date": "2026-08-06", "day": "Thursday", "high": 25, "low": 18, "condition": "Partly Cloudy", "icon": "02d"},
    {"date": "2026-08-07", "day": "Friday", "high": 23, "low": 16, "condition": "Cloudy", "icon": "04d"},
    {"date": "2026-08-08", "day": "Saturday", "high": 27, "low": 19, "condition": "Clear", "icon": "01d"},
    {"date": "2026-08-09", "day": "Sunday", "high": 28, "low": 20, "condition": "Clear", "icon": "01d"},
    {"date": "2026-08-10", "day": "Monday", "high": 22, "low": 15, "condition": "Rain", "icon": "10d"},
]


def test_tc_001_demo_forecast_five_days_london_mumbai_new_york(forecast_call):  # EPMCDMETST-60427-TC-001
    for path, city, expected in (
        ("London", "London", LONDON),
        ("Mumbai", "Mumbai", MUMBAI),
        ("New%20York", "New York", NEW_YORK),
    ):
        resp = forecast_call(path)
        assert resp.status_code == 200, f"{path}: HTTP {resp.status_code}"
        body = resp.json()
        assert body["status"] == "success", f"{path}: status {body.get('status')}"
        assert body["city"] == city, f"{path}: city {body.get('city')}"
        assert body["forecast"] == expected, f"{path}: forecast differs from demo data"


def test_tc_002_upper_case_city_with_space_matches_new_york(forecast_call):  # EPMCDMETST-60427-TC-002
    resp = forecast_call("NEW%20YORK")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "success"
    assert body["city"] == "New York"
    assert body["forecast"] == NEW_YORK


def test_tc_004_generic_forecast_for_city_without_named_data(forecast_call):  # EPMCDMETST-60427-TC-004
    resp = forecast_call("Paris")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "success"
    assert body["city"] == "Paris"
    assert body["forecast"] == GENERIC


def test_tc_005_generic_forecast_at_validator_length_limit(forecast_call):  # EPMCDMETST-60427-TC-005
    city_100 = "a" * 100  # 100 letters, no spaces; _MAX_CITY_LEN = 100 (input_validator.py L11)
    resp = forecast_call(city_100)
    assert resp.status_code == 200, f"HTTP {resp.status_code}"
    body = resp.json()
    assert body["status"] == "success"
    assert body["forecast"] == GENERIC


def test_tc_008_high_not_lower_than_low_on_every_day_mumbai(forecast_call):  # EPMCDMETST-60427-TC-008
    resp = forecast_call("Mumbai")
    assert resp.status_code == 200
    days = resp.json()["forecast"]
    assert len(days) == 5
    for day in days:
        assert day["high"] >= day["low"], f"{day['date']}: high {day['high']} < low {day['low']}"


def test_tc_017_london_five_distinct_dates_ascending(forecast_call):  # EPMCDMETST-60427-TC-017
    resp = forecast_call("London")
    assert resp.status_code == 200
    dates = [day["date"] for day in resp.json()["forecast"]]
    assert dates == ["2026-08-06", "2026-08-07", "2026-08-08", "2026-08-09", "2026-08-10"]
    assert len(set(dates)) == 5
    assert dates == sorted(dates)


def test_tc_031_allowed_punctuation_city_is_accepted(forecast_call):  # EPMCDMETST-60427-TC-031
    resp = forecast_call("St.%20John's")
    assert resp.status_code == 200, f"HTTP {resp.status_code}"
    body = resp.json()
    assert body["status"] == "success"
    assert body["forecast"] == GENERIC
