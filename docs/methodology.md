# Data and evaluation

Each CSV row records units sold on one calendar day for one store and SKU. Use ISO dates (`YYYY-MM-DD`), nonempty store and SKU IDs, and nonnegative integer units. Supply one row per day per series and write explicit zeroes for observed days with zero sales. Duplicate keys fail the load. The pipeline rejects gaps because the baseline relies on consecutive calendar days.

The ETL replaces the SQLite sales snapshot in one transaction. Each series holds out its last configured number of days. The baseline repeats the most recent full season from the training period to predict the holdout. MAE averages absolute errors over every held-out store, SKU, and day. Future forecasts use all observed data and begin the day after each series ends.

The sample is synthetic. Observed sales can understate demand during stockouts. The baseline does not use inventory, promotions, prices, or holidays.
