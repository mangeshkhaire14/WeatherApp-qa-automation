# DEFERRED (user decision): commented out until the latency measurement method is decided (DN-A).
# """Latency checks for GET /api/forecast/<city> in demo mode (cases TC-034 to TC-036).
#
# The case file asks for the server-side elapsed time (from receipt of the GET to sending the response) but does not
# give a measurement method (DN-A). The assertion bodies are present and use the shared helper in automation/api/latency.py.
# The tests stay skipped until DN-A is decided, so no request is sent while they are skipped.
# """
#
# from __future__ import annotations
#
# import pytest
#
# from latency import assert_within_target
#
# LATENCY_DECISION = (
#     "EPMCDMETST-60427 decision needed: the case file gives no server-side timing method (see manifest "
#     "decisions_needed, DN-A). Skipped until a method is chosen."
# )
#
#
# @pytest.mark.skip(reason=LATENCY_DECISION)
# def test_tc_034_london_forecast_within_two_seconds(forecast_call):  # EPMCDMETST-60427-TC-034
#     """GET /api/forecast/London elapsed time is within 2 seconds in demo mode (AC10)."""
#     assert_within_target(lambda: forecast_call("London"), expected_status=None)
#
#
# @pytest.mark.skip(reason=LATENCY_DECISION)
# def test_tc_035_generic_forecast_within_two_seconds(forecast_call):  # EPMCDMETST-60427-TC-035
#     """GET /api/forecast/Paris elapsed time is within 2 seconds in demo mode (AC10)."""
#     assert_within_target(lambda: forecast_call("Paris"), expected_status=None)
#
#
# @pytest.mark.skip(reason=LATENCY_DECISION)
# def test_tc_036_invalid_city_response_within_two_seconds(forecast_call):  # EPMCDMETST-60427-TC-036
#     """GET /api/forecast/London%25 returns 400 within 2 seconds in demo mode (AC10)."""
#     assert_within_target(lambda: forecast_call("London%25"), expected_status=400)
