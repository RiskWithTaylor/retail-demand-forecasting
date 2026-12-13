import csv
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from retail_forecast.__main__ import run
from retail_forecast.etl import load_sales
from retail_forecast.forecast import absolute_errors, seasonal_naive


class ForecastTests(unittest.TestCase):
    def test_season_repeats_across_horizons(self):
        self.assertEqual(seasonal_naive([1, 2, 8, 9], 2, 5), [8, 9, 8, 9, 8])

    def test_holdout_is_excluded_from_training(self):
        self.assertEqual(absolute_errors([2, 4, 7, 9], 2, 2), [5, 5])

    def test_short_series_is_rejected(self):
        with self.assertRaises(ValueError):
            absolute_errors([1, 2, 3], 2, 2)


class PipelineTests(unittest.TestCase):
    def test_demo_writes_forecasts(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            config = folder / "demo.toml"
            output = folder / "forecast.csv"
            config.write_text(
                '[data]\ncsv = "data/sample/sales.csv"\n'
                f'database = {json.dumps((folder / "sales.db").as_posix())}\n'
                f'forecast_csv = {json.dumps(output.as_posix())}\n'
                '[forecast]\nseason = 7\nholdout = 7\nhorizon = 7\n',
                encoding="utf-8",
            )
            self.assertEqual(run(config), 1.5)
            with output.open(newline="", encoding="utf-8") as stream:
                results = list(csv.DictReader(stream))
            self.assertEqual(len(results), 14)
            self.assertEqual(results[0]["date"], "2025-01-22")

    def test_duplicate_rows_preserve_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source, database = folder / "sales.csv", folder / "sales.db"
            header = "date,store_id,sku_id,units\n"
            row = "2025-01-01,A,X,4\n"
            source.write_text(header + row, encoding="utf-8")
            load_sales(source, database)
            duplicate = "2025-01-02,A,X,8\n"
            source.write_text(header + duplicate * 2, encoding="utf-8")
            with self.assertRaises(sqlite3.IntegrityError):
                load_sales(source, database)
            with closing(sqlite3.connect(database)) as connection:
                self.assertEqual(connection.execute("SELECT units FROM daily_sales").fetchall(), [(4,)])
