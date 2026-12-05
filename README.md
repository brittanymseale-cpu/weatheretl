# Weather ETL

A batch ETL (Extract, Transform, Load) pipeline that pulls daily weather data for any city, cleans and aggregates it, and loads it into SQLite with idempotent re-runs.

## Features

- `python etl.py run --city "City" --days N` - run the full extract-transform-load pipeline
- `python etl.py report --city "City"` - view stored weather data for a city
- `python etl.py status` - show the last pipeline run
- Real transform logic: validates records, skips/logs bad data, fixes swapped min/max values, computes daily averages
- Idempotent loading - re-running the pipeline for the same city/date updates existing rows instead of duplicating them
- Aggregate reporting: average/high/low temps and total precipitation across a date range

## Data Source

- Open-Meteo API (free, no API key required) for both geocoding and weather data

## Tech Stack

- Python 3
- requests for API calls
- SQLite for storage
- argparse for the CLI
- pytest for automated testing

## Setup

1. Clone the repo
2. Create a virtual environment and activate it
3. Run `pip install -r requirements.txt`
4. Run `python etl.py run --city "Your City" --days 7`

## Project Structure

- `etl.py` - CLI entry point (run/report/status commands)
- `extract.py` - Open-Meteo API client (geocoding + weather fetch)
- `transform.py` - data cleaning, validation, and aggregation logic
- `db.py` - SQLite schema and idempotent load queries
- `tests/` - pytest suite covering transform logic
- `requirements.txt` - Python dependencies
- `.gitignore` - excludes venv, __pycache__, and the SQLite database

## Running Tests

    pytest -v

## Possible Improvements

- Support multiple cities in a single run
- Export reports to CSV
- Add a scheduled/cron mode for automatic daily runs
- Historical backfill beyond the API's default lookback window
