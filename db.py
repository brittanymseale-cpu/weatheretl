import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "weather.sqlite"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS weather_raw (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            date TEXT NOT NULL,
            temp_max REAL,
            temp_min REAL,
            temp_avg REAL,
            precipitation REAL,
            loaded_at TEXT NOT NULL DEFAULT (datetime('now')),
            UNIQUE(city, date)
        );

        CREATE TABLE IF NOT EXISTS pipeline_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT NOT NULL,
            records_processed INTEGER NOT NULL,
            records_skipped INTEGER NOT NULL,
            run_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    conn.close()


def load_records(clean_records):
    """Insert/update clean weather records. Idempotent: re-running for the same city+date overwrites, not duplicates."""
    conn = get_connection()
    for r in clean_records:
        conn.execute("""
            INSERT INTO weather_raw (city, date, temp_max, temp_min, temp_avg, precipitation)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(city, date) DO UPDATE SET
                temp_max=excluded.temp_max,
                temp_min=excluded.temp_min,
                temp_avg=excluded.temp_avg,
                precipitation=excluded.precipitation,
                loaded_at=datetime('now')
""", (r["city"], r["date"], r["temp_max"], r["temp_min"], r["temp_avg"], r["precipitation"]))
    conn.commit()
    conn.close()


def record_run(city, processed, skipped):
    conn = get_connection()
    conn.execute(
        "INSERT INTO pipeline_runs (city, records_processed, records_skipped) VALUES (?, ?, ?)",
        (city, processed, skipped),
    )
    conn.commit()
    conn.close()


def get_weather_for_city(city):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM weather_raw WHERE city = ? ORDER BY date ASC", (city,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_last_run():
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM pipeline_runs ORDER BY run_at DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None


if __name__ == "__main__":
    init_db()
    print("Database initialized at", DB_PATH)
