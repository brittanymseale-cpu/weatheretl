import sys
import argparse
from extract import fetch_weather
from transform import transform_records, summarize
import db


def run(city, days):
    print(f"Running ETL for {city} ({days} days)...")

    raw = fetch_weather(city, days)
    if raw is None:
        print(f"Error: couldn't fetch weather data for '{city}'. Check the city name.")
        sys.exit(1)

    result = transform_records(raw)
    db.init_db()
    db.load_records(result["records"])
    db.record_run(city, result["total_processed"], result["skipped"])

    summary = summarize(result["records"])
    print(f"Loaded {len(result['records'])} records ({result['skipped']} skipped).")
    if summary:
        print(f"Summary: avg {summary['avg_temp']}C, high {summary['highest_temp']}C, "
              f"low {summary['lowest_temp']}C, total precip {summary['total_precipitation']}mm")


def report(city):
    db.init_db()
    rows = db.get_weather_for_city(city)
    if not rows:
        print(f"No data found for '{city}'. Run the pipeline first with: python etl.py run --city \"{city}\"")
        return

    print(f"\nWeather report for {city}:")
    print(f"{'Date':<12} {'High':>6} {'Low':>6} {'Avg':>6} {'Precip':>7}")
    for r in rows:
        print(f"{r['date']:<12} {r['temp_max']:>6} {r['temp_min']:>6} {r['temp_avg']:>6} {r['precipitation']:>7}")


def status():
    db.init_db()
    last = db.get_last_run()
    if not last:
        print("No pipeline runs yet.")
        return
    print(f"Last run: {last['city']} at {last['run_at']}")
    print(f"Processed: {last['records_processed']}, Skipped: {last['records_skipped']}")


def main():
    parser = argparse.ArgumentParser(description="Weather ETL pipeline")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run the ETL pipeline for a city")
    run_parser.add_argument("--city", required=True, help="City name")
    run_parser.add_argument("--days", type=int, default=7, help="Number of past days to pull")

    report_parser = subparsers.add_parser("report", help="Show stored weather data for a city")
    report_parser.add_argument("--city", required=True, help="City name")

    subparsers.add_parser("status", help="Show the last pipeline run")

    args = parser.parse_args()

    if args.command == "run":
        run(args.city, args.days)
    elif args.command == "report":
        report(args.city)
    elif args.command == "status":
        status()

if __name__ == "__main__":
        main()
