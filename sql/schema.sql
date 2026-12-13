CREATE TABLE IF NOT EXISTS daily_sales (
    date TEXT NOT NULL,
    store_id TEXT NOT NULL,
    sku_id TEXT NOT NULL,
    units INTEGER NOT NULL CHECK (units >= 0),
    PRIMARY KEY (store_id, sku_id, date)
);
