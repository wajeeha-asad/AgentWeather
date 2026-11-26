"""Fetch hourly weather and air-quality data for AgentWeather.

Data source: Open-Meteo APIs (no API key required for non-commercial use).
This script downloads forecast data and saves it as a joined CSV file.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import pandas as pd
import requests

LATITUDE = 30.1575
LONGITUDE = 71.5249
LOCATION_NAME = "Multan, Pakistan"
TIMEZONE = "Asia/Karachi"

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

WEATHER_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation_probability",
    "precipitation",
    "uv_index",
    "wind_speed_10m",
    "wind_direction_10m",
    "weather_code",
]
AIR_QUALITY_VARIABLES = [
    "pm2_5",
    "pm10",
    "european_aqi",
    "us_aqi",
    "ozone",
    "nitrogen_dioxide",
    "sulphur_dioxide",
    "carbon_monoxide",
]


def _get_json(url: str, params: dict[str, Any], timeout: int = 30) -> dict[str, Any]:
    """Request JSON and raise a helpful error for network/API failures."""
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError("API returned an unexpected response format.")
    return payload


def _hourly_to_frame(payload: dict[str, Any], variables: list[str]) -> pd.DataFrame:
    """Convert Open-Meteo hourly response to a timestamp-indexed DataFrame."""
    hourly = payload.get("hourly")
    if not isinstance(hourly, dict) or "time" not in hourly:
        raise ValueError("API response is missing the hourly time series.")

    frame = pd.DataFrame(hourly)
    missing = [name for name in variables if name not in frame.columns]
    if missing:
        raise ValueError(f"API response is missing expected variables: {missing}")

    frame["time"] = pd.to_datetime(frame["time"], errors="coerce")
    frame = frame.dropna(subset=["time"]).set_index("time").sort_index()
    return frame[variables]


def fetch_weather_forecast(forecast_days: int = 7) -> pd.DataFrame:
    """Fetch hourly weather forecast for Multan."""
    if not 1 <= forecast_days <= 16:
        raise ValueError("forecast_days must be between 1 and 16.")

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": ",".join(WEATHER_VARIABLES),
        "forecast_days": forecast_days,
        "timezone": TIMEZONE,
    }
    payload = _get_json(WEATHER_URL, params)
    frame = _hourly_to_frame(payload, WEATHER_VARIABLES)
    frame["location"] = LOCATION_NAME
    frame["latitude"] = LATITUDE
    frame["longitude"] = LONGITUDE
    return frame


def fetch_air_quality_forecast(forecast_days: int = 7) -> pd.DataFrame:
    """Fetch hourly air-quality forecast for Multan."""
    if not 1 <= forecast_days <= 7:
        raise ValueError("Air-quality forecast_days must be between 1 and 7.")

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": ",".join(AIR_QUALITY_VARIABLES),
        "forecast_days": forecast_days,
        "timezone": TIMEZONE,
    }
    payload = _get_json(AIR_QUALITY_URL, params)
    return _hourly_to_frame(payload, AIR_QUALITY_VARIABLES)


def collect_data(forecast_days: int = 7, output_dir: str | Path = "data/raw") -> Path:
    """Fetch weather and AQI, join on hourly timestamps, and save CSV."""
    weather = fetch_weather_forecast(forecast_days)
    air_quality = fetch_air_quality_forecast(min(forecast_days, 7))

    combined = weather.join(air_quality, how="outer").sort_index()
    combined.index.name = "timestamp"
    combined = combined.reset_index()

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    filename = f"multan_weather_aqi_forecast_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv"
    csv_path = output_path / filename
    combined.to_csv(csv_path, index=False)
    return csv_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Download Multan hourly weather and AQI forecast data.")
    parser.add_argument("--forecast-days", type=int, default=7, help="Weather forecast horizon (1-7 days).")
    parser.add_argument("--output-dir", default="data/raw", help="Directory to save the resulting CSV.")
    args = parser.parse_args()

    try:
        saved_path = collect_data(args.forecast_days, args.output_dir)
    except (requests.RequestException, ValueError, KeyError) as exc:
        raise SystemExit(f"Data collection failed: {exc}") from exc

    print(f"Data collection successful! Saved: {saved_path}")


if __name__ == "__main__":
    main()
