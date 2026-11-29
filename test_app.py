
"""Automated tests for AirSaathi AI."""

import pytest
from unittest.mock import patch, Mock

from air_quality import classify_aqi
from air_quality import search_location, get_air_quality
from impact import calculate_savings, EMISSION_FACTORS
from ai_assistant import generate_recommendations


# 1. AQI CLASSIFICATION TESTS

@pytest.mark.parametrize("aqi, expected", [
    (0, "Good"),
    (50, "Good"),
    (51, "Moderate"),
    (100, "Moderate"),
    (101, "Unhealthy for Sensitive Groups"),
    (150, "Unhealthy for Sensitive Groups"),
    (151, "Unhealthy"),
    (200, "Unhealthy"),
    (201, "Very Unhealthy"),
    (300, "Very Unhealthy"),
    (301, "Hazardous"),
    (500, "Hazardous"),
    (-1, "Unavailable"),
    (None, "Unavailable")
])
def test_aqi_classification(aqi, expected):
    assert classify_aqi(aqi) == expected


# 2. CARBON IMPACT TESTS

def test_car_to_bus():
    assert calculate_savings(10, "Car", "Bus", 22) == 24.64


def test_car_to_walking():
    assert calculate_savings(10, "Car", "Walking", 22) == 42.24


def test_same_transport():
    assert calculate_savings(10, "Car", "Car", 22) == 0


def test_zero_distance():
    assert calculate_savings(0, "Car", "Bus", 22) == 0


def test_zero_days():
    assert calculate_savings(10, "Car", "Bus", 0) == 0


def test_increased_emissions():
    assert calculate_savings(10, "Walking", "Car", 22) < 0


def test_negative_distance():
    with pytest.raises(ValueError):
        calculate_savings(-10, "Car", "Bus", 22)


def test_negative_days():
    with pytest.raises(ValueError):
        calculate_savings(10, "Car", "Bus", -1)


def test_invalid_transport():
    with pytest.raises(ValueError):
        calculate_savings(10, "Invalid", "Bus", 22)


def test_invalid_alternative():
    with pytest.raises(ValueError):
        calculate_savings(10, "Car", "Invalid", 22)


def test_emission_factors():
    assert all(
        value >= 0 for value in EMISSION_FACTORS.values()
    )


# 3. LOCATION API TESTS

@patch("air_quality.requests.get")
def test_location_search(mock_get):

    search_location.clear()

    response = Mock()
    response.json.return_value = {
        "results": [
            {
                "name": "Chennai",
                "latitude": 13.08,
                "longitude": 80.27,
                "country": "India"
            }
        ]
    }

    mock_get.return_value = response

    results = search_location("Chennai")

    assert len(results) == 1
    assert results[0]["name"] == "Chennai"
    assert mock_get.call_args.kwargs["timeout"] == 10

    search_location.clear()


@patch("air_quality.requests.get")
def test_empty_location(mock_get):

    search_location.clear()

    response = Mock()
    response.json.return_value = {}
    mock_get.return_value = response

    assert search_location("UnknownCity") == []

    search_location.clear()


# 4. AIR QUALITY API TEST

@patch("air_quality.requests.get")
def test_air_quality(mock_get):

    get_air_quality.clear()

    response = Mock()
    response.json.return_value = {
        "current": {
            "us_aqi": 120,
            "pm2_5": 40,
            "pm10": 70
        }
    }

    mock_get.return_value = response

    result = get_air_quality(13.08, 80.27)

    assert result["current"]["us_aqi"] == 120
    assert result["current"]["pm2_5"] == 40

    get_air_quality.clear()


# 5. GENAI SECURITY AND INTEGRATION TESTS

def test_missing_api_key(monkeypatch):

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(ValueError):
        generate_recommendations({}, {})


@patch("ai_assistant.genai.Client")
def test_ai_generation(mock_client, monkeypatch):

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    client = mock_client.return_value

    client.models.generate_content.return_value.text = (
        "Avoid outdoor exercise during severe smog."
    )

    result = generate_recommendations(
        {"location": "Chennai"},
        {"us_aqi": 180}
    )

    assert isinstance(result, str)
    assert len(result) > 0
    client.models.generate_content.assert_called_once()


@patch("ai_assistant.genai.Client")
def test_empty_ai_response(mock_client, monkeypatch):

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    client = mock_client.return_value
    client.models.generate_content.return_value.text = ""

    with pytest.raises(RuntimeError):
        generate_recommendations({}, {})
