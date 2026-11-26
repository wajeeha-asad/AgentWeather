"""Unit tests for AgentWeather ingestion helpers (no live API calls)."""
import unittest
from unittest.mock import Mock, patch

import pandas as pd
import requests

from src.data_ingestion import (
    WEATHER_VARIABLES,
    _get_json,
    _hourly_to_frame,
    fetch_weather_forecast,
)


class DataIngestionTests(unittest.TestCase):
    def sample_payload(self):
        return {
            "hourly": {
                "time": ["2026-01-01T00:00", "2026-01-01T01:00"],
                "temperature_2m": [12.0, 13.0],
                "relative_humidity_2m": [70, 68],
                "precipitation_probability": [0, 10],
                "precipitation": [0.0, 0.1],
                "uv_index": [0, 1],
                "wind_speed_10m": [5.0, 6.0],
                "wind_direction_10m": [180, 190],
                "weather_code": [1, 2],
            }
        }

    def test_hourly_payload_converts_to_datetime_index(self):
        frame = _hourly_to_frame(self.sample_payload(), WEATHER_VARIABLES)
        self.assertEqual(len(frame), 2)
        self.assertIsInstance(frame.index, pd.DatetimeIndex)
        self.assertIn("temperature_2m", frame.columns)

    def test_missing_hourly_section_raises(self):
        with self.assertRaises(ValueError):
            _hourly_to_frame({}, WEATHER_VARIABLES)

    def test_missing_variable_raises(self):
        with self.assertRaises(ValueError):
            _hourly_to_frame({"hourly": {"time": ["2026-01-01T00:00"]}}, WEATHER_VARIABLES)

    @patch("src.data_ingestion._get_json")
    def test_weather_fetch_adds_location_metadata(self, mock_get):
        mock_get.return_value = self.sample_payload()
        frame = fetch_weather_forecast(2)
        self.assertEqual(frame["location"].iloc[0], "Multan, Pakistan")
        self.assertEqual(frame["latitude"].iloc[0], 30.1575)

    @patch("src.data_ingestion.requests.get")
    def test_http_error_is_propagated(self, mock_get):
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("bad request")
        mock_get.return_value = response
        with self.assertRaises(requests.HTTPError):
            _get_json("https://example.com", {})

    def test_invalid_forecast_days(self):
        with self.assertRaises(ValueError):
            fetch_weather_forecast(0)
        with self.assertRaises(ValueError):
            fetch_weather_forecast(17)


if __name__ == "__main__":
    unittest.main()
