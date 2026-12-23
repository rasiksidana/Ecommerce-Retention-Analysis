# Building the Power BI report

The `.pbix` file is made by hand in Power BI Desktop (free, Windows only).

1. Run `python src/export_powerbi.py`. It writes four CSV files to `powerbi/data/`.
2. In Power BI Desktop, choose **Get data > Text/CSV** and load all four. Check that `purchase_month` is a Date in every table and that `review_score` and `order_value` are decimal numbers.
3. In **Model view**, create these relationships. Each is one-to-many with single-direction filtering:
   - `dim_month[purchase_month]` to `fact_orders[purchase_month]`
   - `dim_month[purchase_month]` to `fact_first_orders[purchase_month]`
   - `dim_state[customer_state]` to `fact_orders[customer_state]`
   - `dim_state[customer_state]` to `fact_first_orders[customer_state]`
4. Add the measures in [`measures.dax`](measures.dax).
5. Select `dim_month[month_label]` and use **Sort by column** to sort it by `purchase_month`.
6. Build one page:

| Visual | Fields |
|---|---|
| Slicers | `dim_state[customer_state]`, `dim_month[year]` |
| Cards | Orders, Late Rate, Late Order Value, Avg Review, Repeat Rate 180d |
| Column chart | `fact_orders[timing]` by Avg Review |
| Line chart | `dim_month[month_label]` by Late Rate |
| Bar chart | `dim_state[customer_state]` by Late Rate, filtered to Orders of at least 500 |
| Bar chart | `fact_first_orders[is_late]` by Repeat Rate 180d |

## Check your numbers

With no slicers selected, the cards should match the SQL results:

| Measure | Expected |
|---|---|
| Orders | 96,470 |
| Late Orders | 6,534 |
| Late Rate | 6.8% |
| Late Order Value | R$1,150,892 |
| First-Time Customers | 52,179 |
| Customers Who Came Back | 961 |
| Repeat Rate 180d | 1.8% |
