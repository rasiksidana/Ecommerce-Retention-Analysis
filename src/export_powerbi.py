"""Export clean tables for Power BI: two fact tables and two lookups."""
import duckdb

from build_db import ROOT

OUT = ROOT / "powerbi" / "data"

EXPORTS = {
    "fact_orders": """
        SELECT order_id, customer_state, purchase_month, purchased_at::DATE AS purchase_date,
               order_value, delivery_days, days_late, is_late::INT AS is_late,
               seller_missed_handover::INT AS seller_missed_handover, review_score,
               surveyed_before_arrival::INT AS surveyed_before_arrival,
               CASE WHEN days_late <= -8 THEN '1. 8+ days early'
                    WHEN days_late <= 0  THEN '2. 0-7 days early'
                    WHEN days_late <= 3  THEN '3. 1-3 days late'
                    WHEN days_late <= 7  THEN '4. 4-7 days late'
                    WHEN days_late <= 14 THEN '5. 8-14 days late'
                    ELSE                      '6. 15+ days late' END AS timing
        FROM fact_orders WHERE is_delivered ORDER BY purchased_at, order_id""",
    "fact_first_orders": """
        SELECT order_id, customer_state, purchase_month, is_late::INT AS is_late,
               came_back::INT AS came_back
        FROM first_orders WHERE has_full_window ORDER BY purchased_at, order_id""",
    "dim_month": """
        SELECT m::DATE AS purchase_month, YEAR(m) AS year, STRFTIME(m, '%b %Y') AS month_label
        FROM generate_series(DATE '2016-09-01', DATE '2018-08-01', INTERVAL 1 MONTH) t(m)""",
    "dim_state": "SELECT DISTINCT customer_state FROM fact_orders ORDER BY 1",
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(ROOT / "data" / "olist.duckdb"), read_only=True) as con:
        for name, sql in EXPORTS.items():
            con.execute(f"COPY ({sql}) TO '{OUT / (name + '.csv')}' (HEADER)")
            print("Wrote", name)


if __name__ == "__main__":
    main()
