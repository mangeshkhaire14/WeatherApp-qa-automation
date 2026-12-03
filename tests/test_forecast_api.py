import pytest

pytestmark = pytest.mark.api


class FakeForecastService:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def get_forecast(self, city, lat, lon):
        self.calls.append((city, lat, lon))
        return self.response


def test_forecast_api_returns_success_payload(weather_client, weather_module, monkeypatch):
    service = FakeForecastService(
        {
            "status": "success",
            "city": "London",
            "country": "GB",
            "forecast": [],
            "last_updated": "2026-12-02T10:00:00+00:00",
            "cache_hit": False,
            "stale": False,
        }
    )
    monkeypatch.setattr(weather_module, "get_forecast_service", lambda: service)

    response = weather_client.get("/api/forecast/London?lat=51.5&lon=-0.12")

    assert response.status_code == 200
    assert response.json["city"] == "London"
    assert service.calls == [("London", 51.5, -0.12)]


def test_forecast_api_rejects_invalid_city_before_service_call(weather_client, weather_module, monkeypatch):
    monkeypatch.setattr(
        weather_module,
        "get_forecast_service",
        lambda: (_ for _ in ()).throw(AssertionError("service must not be called")),
    )

    response = weather_client.get("/api/forecast/invalid%21city")

    assert response.status_code == 400
    assert response.json["code"] == "INVALID_INPUT"


def test_forecast_api_requires_coordinate_pair(weather_client, weather_module, monkeypatch):
    monkeypatch.setattr(
        weather_module,
        "get_forecast_service",
        lambda: (_ for _ in ()).throw(AssertionError("service must not be called")),
    )

    response = weather_client.get("/api/forecast/London?lat=51.5")

    assert response.status_code == 400
    assert response.json["code"] == "INVALID_INPUT"


def test_forecast_service_failure_maps_to_503(weather_client, weather_module, monkeypatch):
    service = FakeForecastService(
        {"status": "error", "code": "FORECAST_UNAVAILABLE", "message": "unavailable"}
    )
    monkeypatch.setattr(weather_module, "get_forecast_service", lambda: service)

    response = weather_client.get("/api/forecast/London")

    assert response.status_code == 503
    assert response.json["code"] == "FORECAST_UNAVAILABLE"


def test_legacy_weather_route_uses_demo_mode(weather_client):
    response = weather_client.post("/weather", json={"city": "London"})

    assert response.status_code == 200
    assert response.json["city"] == "London"
    assert response.json["mode"].startswith("DEMO")


def test_legacy_weather_route_requires_city(weather_client):
    response = weather_client.post("/weather", json={})

    assert response.status_code == 400
    assert response.json["error"] == "City name is required"
