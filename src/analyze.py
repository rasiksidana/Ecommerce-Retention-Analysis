"""Run the SQL analysis and the statistical checks; write results to reports/."""
import json

import duckdb
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.proportion import confint_proportions_2indep, proportion_confint

from build_db import DATA_END, ROOT, build_tables

DB = ROOT / "data" / "olist.duckdb"
RESULTS = ROOT / "reports" / "results"


def run_queries(con) -> dict:
    RESULTS.mkdir(parents=True, exist_ok=True)
    frames = {}
    for path in sorted((ROOT / "sql").glob("1*.sql")):
        df = con.execute(path.read_text()).df()
        df.to_csv(RESULTS / f"{path.stem}.csv", index=False, float_format="%.4f")
        frames[path.stem] = df
    return frames


def keep_top(series, n):
    return series.where(series.isin(series.value_counts().index[:n]), "other")


def compare_rates(con) -> dict:
    """Repeat rate after on-time and late first orders, with 95% intervals."""
    rows = con.execute(
        "SELECT is_late, SUM(came_back::INT), COUNT(*) FROM first_orders "
        "WHERE has_full_window GROUP BY 1 ORDER BY 1"
    ).fetchall()
    (_, k0, n0), (_, k1, n1) = [tuple(map(int, r)) for r in rows]
    lo, hi = confint_proportions_2indep(k1, n1, k0, n0)
    return {
        "on_time": {"customers": n0, "came_back": k0, "rate": k0 / n0,
                    "ci": list(proportion_confint(k0, n0, method="wilson"))},
        "late": {"customers": n1, "came_back": k1, "rate": k1 / n1,
                 "ci": list(proportion_confint(k1, n1, method="wilson"))},
        "gap": k1 / n1 - k0 / n0,
        "gap_ci": [lo, hi],
        "extra_customers_if_gap_closed": n1 * (k0 / n0 - k1 / n1),
    }


def adjusted_logit(con) -> dict:
    """Odds of coming back within the window, holding other factors fixed."""
    df = con.execute(
        "SELECT came_back::INT AS came_back, is_late::INT AS late, LN(order_value) AS log_value, "
        "purchase_month::VARCHAR AS month, customer_state AS state, category "
        "FROM first_orders WHERE has_full_window AND order_value > 0 "
        "AND purchase_month >= DATE '2017-01-01'"
    ).df()
    df["state"] = keep_top(df["state"], 12)
    df["category"] = keep_top(df["category"], 15)
    fit = smf.logit("came_back ~ late + log_value + C(month) + C(state) + C(category)", df).fit(disp=0)
    return {"odds_ratio": float(np.exp(fit.params["late"])),
            "ci": np.exp(fit.conf_int().loc["late"]).tolist(),
            "p": float(fit.pvalues["late"]), "customers": len(df)}


def cox_model(con) -> dict:
    """Time to next order, using every customer's available follow-up."""
    df = con.execute(
        "SELECT is_late::INT AS late, LN(order_value) AS log_value, "
        "purchase_month::VARCHAR AS month, customer_state AS state, "
        "COALESCE(next_purchased_at <= data_end, FALSE)::INT AS event, "
        "EPOCH(LEAST(COALESCE(next_purchased_at, data_end), data_end) - delivered_at) / 86400.0 AS days "
        "FROM first_orders, params WHERE order_value > 0 "
        "AND delivered_at < data_end - INTERVAL 1 DAY"
    ).df()
    strata = df["month"] + keep_top(df["state"], 7)
    fit = sm.PHReg(df["days"], df[["late", "log_value"]].astype(float), status=df["event"],
                   strata=strata.values, ties="efron").fit()
    return {"hazard_ratio": float(np.exp(fit.params[0])),
            "ci": np.exp(fit.conf_int()[0]).tolist(),
            "p": float(fit.pvalues[0]), "customers": len(df)}


def window_sensitivity(con) -> list:
    """Repeat the comparison with shorter and longer windows."""
    out = []
    for days in (90, 180, 365):
        build_tables(con, window_days=days)
        r = compare_rates(con)
        out.append({"window_days": days, "on_time_rate": r["on_time"]["rate"],
                    "late_rate": r["late"]["rate"], "gap_ci": r["gap_ci"]})
    build_tables(con)
    return out


def main() -> None:
    with duckdb.connect(str(DB)) as con:
        run_queries(con)
        stats = {"data_end": DATA_END, "retention_180d": compare_rates(con),
                 "logit": adjusted_logit(con), "cox": cox_model(con),
                 "window_sensitivity": window_sensitivity(con)}
        repeat_value = con.execute(
            "SELECT AVG(order_value) FROM fact_orders WHERE is_delivered AND order_number > 1"
        ).fetchone()[0]
        stats["avg_repeat_order_value"] = repeat_value
    (RESULTS / "stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
