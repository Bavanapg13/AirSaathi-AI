"""Location search and air quality data retrieval."""

import requests
import streamlit as st


@st.cache_data(ttl=3600)
def search_location(city):
    """Convert a city name into geographic coordinates."""
    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": city.strip(),
            "count": 5,
            "language": "en",
            "format": "json"
        },
        timeout=10
    )
    response.raise_for_status()
    return response.json().get("results", [])


@st.cache_data(ttl=900)
def get_air_quality(latitude, longitude):
    """Retrieve current modeled air quality and forecast."""
    response = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "us_aqi,pm2_5,pm10",
            "hourly": "us_aqi,pm2_5,pm10",
            "timezone": "auto",
            "forecast_days": 2
        },
        timeout=10
    )
    response.raise_for_status()
    return response.json()


def classify_aqi(aqi):
    """Classify air quality using the US AQI scale."""
    if aqi is None or aqi < 0:
        return "Unavailable"
    if aqi <= 50:
        return "Good"
    if aqi <= 100:
        return "Moderate"
    if aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    if aqi <= 200:
        return "Unhealthy"
    if aqi <= 300:
        return "Very Unhealthy"
    return "Hazardous"