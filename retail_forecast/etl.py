"""Validate CSV input and replace the SQLite sales snapshot."""

import csv
import sqlite3
from datetime import date
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"
COLUMNS = ("date", "store_id", "sku_id", "units")


def load_sales(source: Path, database: Path) -> None:
    with source.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not set(COLUMNS).issubset(reader.fieldnames or []):
            raise ValueError(f"CSV requires the columns {COLUMNS}")
        rows = []
        for line, row in enumerate(reader, start=2):
            try:
                day = date.fromisoformat(row["date"])
                store = row["store_id"].strip()
                sku = row["sku_id"].strip()
                units = int(row["units"])
                if day.isoformat() != row["date"] or not store or not sku or units < 0:
                    raise ValueError
            except (ValueError, TypeError, AttributeError) as error:
                raise ValueError(f"Invalid sales row at line {line}") from error
            rows.append((day.isoformat(), store, sku, units))
    if not rows:
        raise ValueError("Sales CSV must contain at least one row")

    database.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database)
    try:
        connection.executescript(SCHEMA.read_text(encoding="utf-8"))
        with connection:
            connection.execute("DELETE FROM daily_sales")
            connection.executemany(
                "INSERT INTO daily_sales (date, store_id, sku_id, units) VALUES (?, ?, ?, ?)",
                rows,
            )
    finally:
        connection.close()
