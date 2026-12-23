"""Load the raw Olist CSVs into DuckDB and build the analysis tables."""
import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]

# Table name -> (file name, published row count). The translation file is only a
# lookup, and copies of it differ by a row or two, so its count is not checked.
SOURCES = {
    "customers": ("olist_customers_dataset.csv", 99_441),
    "order_items": ("olist_order_items_dataset.csv", 112_650),
    "order_reviews": ("olist_order_reviews_dataset.csv", 99_224),
    "orders": ("olist_orders_dataset.csv", 99_441),
    "products": ("olist_products_dataset.csv", 32_951),
    "sellers": ("olist_sellers_dataset.csv", 3_095),
    "category_translation": ("product_category_name_translation.csv", None),
}

# Orders drop to a handful a day after this date, so follow-up stops here.
DATA_END = "2018-08-29"
WINDOW_DAYS = 180


def load_raw(con, raw_dir: Path) -> None:
    for table, (filename, expected) in SOURCES.items():
        con.execute(
            f"CREATE OR REPLACE TABLE {table} AS "
            "SELECT * FROM read_csv(?, header=true, quote='\"', escape='\"')",
            [str(raw_dir / filename)],
        )
        rows = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        if expected is not None and rows != expected:
            raise ValueError(f"{filename}: expected {expected:,} rows, loaded {rows:,}")


def build_tables(con, window_days: int = WINDOW_DAYS, data_end: str = DATA_END) -> None:
    con.execute(
        "CREATE OR REPLACE TABLE params AS "
        "SELECT CAST(? AS TIMESTAMP) AS data_end, CAST(? AS INTEGER) AS window_days",
        [data_end, window_days],
    )
    for name in ("01_staging.sql", "02_first_orders.sql"):
        con.execute((ROOT / "sql" / name).read_text())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "olist.duckdb")
    args = parser.parse_args()
    with duckdb.connect(str(args.db)) as con:
        load_raw(con, args.raw)
        build_tables(con)
        n = con.execute("SELECT COUNT(*) FROM fact_orders WHERE is_delivered").fetchone()[0]
    print(f"Built {args.db} with {n:,} delivered orders")


if __name__ == "__main__":
    main()
