# Phase 2 — Data Collection

## Source

AgentWeather currently uses the Open-Meteo public APIs. The initial collection pipeline does not require an API key.

- Weather forecast API: https://api.open-meteo.com/v1/forecast
- Air-quality API: https://air-quality-api.open-meteo.com/v1/air-quality
- Forecast location: Multan, Pakistan
- Coordinates used: latitude 30.1575, longitude 71.5249
- Time zone: Asia/Karachi

## Weather fields

- temperature_2m
- relative_humidity_2m
- precipitation_probability
- precipitation
- uv_index
- wind_speed_10m
- wind_direction_10m
- weather_code

## Air-quality fields

- pm2_5
- pm10
- european_aqi
- us_aqi
- ozone
- nitrogen_dioxide
- sulphur_dioxide
- carbon_monoxide

## Run collection

From the repository root, with the project virtual environment activated:

```bash
python -m src.data_ingestion
```

Specify a shorter forecast:

```bash
python -m src.data_ingestion --forecast-days 2
```

Choose a different output directory:

```bash
python -m src.data_ingestion --output-dir data/raw
```

The script joins the weather and air-quality series on their hourly timestamps and writes a timestamped CSV to `data/raw/`.

## Notes and limitations

- The forecast APIs return forecast values, not historical observations. Historical weather collection will be added separately using the archive endpoint in a later dataset milestone.
- Forecast availability and coverage can vary by variable and API.
- This initial version does not yet establish forecast accuracy; evaluation requires comparing forecasts against later observations.
- Do not commit large raw datasets by default. The repository's .gitignore excludes files inside data/raw.
