"""Build dashboard/index.html: one self-contained page with the data inside."""
import json

import duckdb

from build_db import ROOT

STATE_NAMES = {
    "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapá", "BA": "Bahia", "CE": "Ceará",
    "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
    "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso", "PA": "Pará",
    "PB": "Paraíba", "PE": "Pernambuco", "PI": "Piauí", "PR": "Paraná", "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte", "RO": "Rondônia", "RR": "Roraima", "RS": "Rio Grande do Sul",
    "SC": "Santa Catarina", "SE": "Sergipe", "SP": "São Paulo", "TO": "Tocantins",
}

ORDERS_SQL = """
SELECT customer_state, STRFTIME(purchase_month, '%Y-%m'),
       CASE WHEN days_late <= -8 THEN 1 WHEN days_late <= 0 THEN 2 WHEN days_late <= 3 THEN 3
            WHEN days_late <= 7 THEN 4 WHEN days_late <= 14 THEN 5 ELSE 6 END AS timing,
       COUNT(*)::INT, ROUND(SUM(order_value), 2), COUNT(review_score)::INT, COALESCE(SUM(review_score), 0)
FROM fact_orders WHERE is_delivered GROUP BY ALL ORDER BY ALL"""

FIRST_SQL = """
SELECT customer_state, STRFTIME(purchase_month, '%Y-%m'), is_late::INT, COUNT(*)::INT, SUM(came_back::INT)::INT
FROM first_orders WHERE has_full_window GROUP BY ALL ORDER BY ALL"""


def main() -> None:
    with duckdb.connect(str(ROOT / "data" / "olist.duckdb"), read_only=True) as con:
        data = {"orders": con.execute(ORDERS_SQL).fetchall(), "first": con.execute(FIRST_SQL).fetchall(),
                "names": STATE_NAMES}
    template = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
    page = template.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    (ROOT / "dashboard" / "index.html").write_text(page, encoding="utf-8")
    print("Wrote dashboard/index.html")


if __name__ == "__main__":
    main()
