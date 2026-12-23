"""Check the table logic on a tiny made-up dataset where the answers are known."""
import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_db import build_tables  # noqa: E402

# order, person, purchased, delivered, promised
ORDERS = [
    ("a1", "ann", "2018-01-01 10:00", "2018-01-10 23:00", "2018-01-10"),  # last promised day: on time
    ("a2", "ann", "2018-02-01 10:00", "2018-02-05 09:00", "2018-02-10"),  # came back after 22 days
    ("b1", "bob", "2018-01-01 10:00", "2018-01-11 00:01", "2018-01-10"),  # one day late
    ("b2", "bob", "2018-01-05 10:00", "2018-01-08 09:00", "2018-01-20"),  # ordered BEFORE b1 arrived
    ("c1", "cat", "2018-01-01 10:00", "2018-01-05 09:00", "2018-01-10"),
    ("c2", "cat", "2018-08-01 10:00", "2018-08-05 09:00", "2018-08-10"),  # outside 180 days
    ("d1", "dan", "2018-06-01 10:00", "2018-06-05 09:00", "2018-06-10"),  # too recent to judge
    ("e1", "eve", "2018-01-01 10:00", None, "2018-01-10"),                 # never delivered
]


@pytest.fixture
def con():
    c = duckdb.connect()
    c.execute("CREATE TABLE orders (order_id VARCHAR, customer_id VARCHAR, order_status VARCHAR, "
              "order_purchase_timestamp TIMESTAMP, order_delivered_carrier_date TIMESTAMP, "
              "order_delivered_customer_date TIMESTAMP, order_estimated_delivery_date TIMESTAMP)")
    c.execute("CREATE TABLE customers (customer_id VARCHAR, customer_unique_id VARCHAR, customer_state VARCHAR)")
    c.execute("CREATE TABLE order_items (order_id VARCHAR, product_id VARCHAR, seller_id VARCHAR, "
              "shipping_limit_date TIMESTAMP, price DOUBLE, freight_value DOUBLE)")
    c.execute("CREATE TABLE order_reviews (order_id VARCHAR, review_score INT, review_creation_date TIMESTAMP)")
    c.execute("CREATE TABLE sellers (seller_id VARCHAR, seller_state VARCHAR)")
    c.execute("CREATE TABLE products (product_id VARCHAR, product_category_name VARCHAR)")
    c.execute("CREATE TABLE category_translation (product_category_name VARCHAR, "
              "product_category_name_english VARCHAR)")
    for oid, person, bought, delivered, promised in ORDERS:
        status = "delivered" if delivered else "shipped"
        c.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?)",
                  [oid, "c_" + oid, status, bought, bought, delivered, promised])
        c.execute("INSERT INTO customers VALUES (?,?,'SP')", ["c_" + oid, person])
        # Two items and two reviews per order: a careless join would give four rows.
        c.execute("INSERT INTO order_items VALUES (?,'p','s','2018-12-31',10,1),(?,'p','s','2018-12-31',10,1)",
                  [oid, oid])
        c.execute("INSERT INTO order_reviews VALUES (?,1,'2018-01-10'),(?,5,'2018-01-10')", [oid, oid])
    build_tables(c)
    return c


def test_joins_do_not_multiply_orders_or_money(con):
    assert con.execute("SELECT COUNT(*), SUM(order_value) FROM fact_orders").fetchone() == (8, 8 * 22)
    assert con.execute("SELECT DISTINCT review_score FROM fact_orders").fetchall() == [(3.0,)]


def test_late_means_after_the_promised_day(con):
    late = dict(con.execute("SELECT order_id, is_late FROM fact_orders").fetchall())
    assert late["a1"] is False
    assert late["b1"] is True


def test_came_back_rules(con):
    rows = {r[0]: r[1:] for r in con.execute(
        "SELECT customer_unique_id, came_back, has_full_window FROM first_orders").fetchall()}
    assert rows["ann"] == (True, True)
    assert rows["bob"] == (False, True)
    assert rows["cat"] == (False, True)
    assert rows["dan"][1] is False
    assert "eve" not in rows
