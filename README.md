# Retail Demand Forecasting

Forecast daily units sold by store and SKU. The demo validates sales CSV data, loads a SQLite snapshot, evaluates a seasonal-naive baseline on a chronological holdout, and writes future forecasts.

## Quick start

Use Python 3.11 or newer. From the repository root:

```sh
python -m retail_forecast --config config/default.toml
python -m unittest discover -s tests -v
```

The bundled data is synthetic. The command prints holdout MAE and creates `artifacts/sales.sqlite` and `artifacts/forecasts.csv`. Edit the TOML file to point to your own CSV. Paths in the configuration are relative to the repository root when you run the command there.

| Path | Purpose |
| --- | --- |
| `retail_forecast/` | CSV validation, SQLite ETL, forecasting, and CLI |
| `sql/` | Daily sales schema |
| `data/sample/` | Synthetic example data |
| `config/` | Input paths and forecasting settings |
| `notebooks/` | Exploration and baseline walkthrough |
| `tests/` | ETL, forecasting, and pipeline tests |
| `.github/workflows/` | GitHub Actions CI |

See [data and evaluation notes](docs/methodology.md) for the input contract and baseline limits.
