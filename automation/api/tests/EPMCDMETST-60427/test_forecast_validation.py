"""API checks for input validation on GET /api/forecast/<city> in demo mode.

Messages are the exact strings in src/weather_app/validators/input_validator.py, as cited by each case.
Each test carries its case ID in a comment.
"""

from __future__ import annotations

INVALID_CHARS = (
    "City name contains invalid characters. Only letters, spaces, hyphens, apostrophes, and dots are allowed."
)


def test_tc_003_post_to_forecast_endpoint_not_allowed(forecast_call):  # EPMCDMETST-60427-TC-003
    resp = forecast_call("London", method="POST")
    assert resp.status_code == 405, f"HTTP {resp.status_code}"


def test_tc_006_city_one_character_over_limit_rejected(forecast_call):  # EPMCDMETST-60427-TC-006
    city_101 = "a" * 101  # _MAX_CITY_LEN = 100 plus 1 (input_validator.py L11)
    resp = forecast_call(city_101)
    assert resp.status_code == 400, f"HTTP {resp.status_code}"
    body = resp.json()
    assert body["status"] == "error"
    assert body["code"] == "INVALID_INPUT"
    assert body["message"] == "City name too long (max 100 chars)."


def test_tc_009_empty_city_segment_returns_not_found(forecast_call):  # EPMCDMETST-60427-TC-009
    resp = forecast_call("")
    assert resp.status_code == 404, f"HTTP {resp.status_code}"
    assert "forecast" not in resp.text, "a 404 must not carry a forecast body"


def test_tc_032_city_with_disallowed_character_rejected(forecast_call):  # EPMCDMETST-60427-TC-032
    resp = forecast_call("London%25")  # London%
    assert resp.status_code == 400, f"HTTP {resp.status_code}"
    body = resp.json()
    assert body["status"] == "error"
    assert body["code"] == "INVALID_INPUT"
    assert body["message"] == INVALID_CHARS


def test_tc_033_city_of_only_spaces_rejected(forecast_call):  # EPMCDMETST-60427-TC-033
    resp = forecast_call("%20%20%20")  # three spaces, URL-encoded
    assert resp.status_code == 400, f"HTTP {resp.status_code}"
    body = resp.json()
    assert body["code"] == "INVALID_INPUT"
    # Exact text from input_validator.py L24 (review concern: the case said 'says the city name cannot be blank').
    assert body["message"] == "City name cannot be blank."
