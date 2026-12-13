"""Run the configured retail forecasting demo."""

import argparse
import csv
import sqlite3
import tomllib
from contextlib import closing
from datetime import date, timedelta
from itertools import groupby
from pathlib import Path
from statistics import mean

from .etl import load_sales
from .forecast import absolute_errors, seasonal_naive


def run(config_path: Path) -> float:
    with config_path.open("rb") as stream:
        config = tomllib.load(stream)
    data = config["data"]
    options = config["forecast"]
    season, holdout, horizon = (options[key] for key in ("season", "holdout", "horizon"))
    if any(type(value) is not int or value < 1 for value in (season, holdout, horizon)):
        raise ValueError("season, holdout, and horizon must be positive integers")

    database = Path(data["database"])
    load_sales(Path(data["csv"]), database)
    errors = []
    forecasts = []
    with closing(sqlite3.connect(database)) as connection:
        sales = connection.execute(
            "SELECT store_id, sku_id, date, units FROM daily_sales ORDER BY store_id, sku_id, date"
        )
        for (store, sku), records in groupby(sales, key=lambda row: row[:2]):
            rows = list(records)
            first_day = date.fromisoformat(rows[0][2])
            last_day = date.fromisoformat(rows[-1][2])
            if (last_day - first_day).days + 1 != len(rows):
                raise ValueError(f"Missing daily sales for {store}/{sku}")
            units = [row[3] for row in rows]
            try:
                errors.extend(absolute_errors(units, season, holdout))
            except ValueError as error:
                raise ValueError(f"{store}/{sku}: {error}") from error
            predictions = seasonal_naive(units, season, horizon)
            for offset, prediction in enumerate(predictions, start=1):
                forecasts.append(((last_day + timedelta(days=offset)).isoformat(), store, sku, prediction))

    destination = Path(data["forecast_csv"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("date", "store_id", "sku_id", "forecast_units"))
        writer.writerows(forecasts)
    return mean(errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("config/default.toml"))
    args = parser.parse_args()
    print(f"Holdout MAE: {run(args.config):.2f} units")
