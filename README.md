# Do late deliveries stop customers coming back?

An analysis of 96,470 delivered orders from Olist, a Brazilian online marketplace, using SQL and Python.

**Short answer: mostly no.** Late deliveries badly hurt reviews, but very few customers order again even when everything goes right.

| | On time | Late |
|---|---|---|
| Delivered orders | 89,936 | 6,534 (6.8%) |
| Average review | 4.29 | 2.27 |
| 1 or 2 star reviews | 9% | 62% |
| Ordered again within 180 days | 1.9% | 1.4% |

[Two-page summary (PDF)](reports/summary.pdf) · [Interactive dashboard](dashboard/index.html) (download it and open it in a browser)

## What I found

**Reviews fall sharply when the promised date is missed.** For orders that took equally long, late ones score more than a star lower than on-time ones.

![Average review by delivery timing](reports/figures/reviews_by_lateness.png)

**Late orders are often reviewed before they arrive.** 75% of late orders with a review were surveyed before delivery. Among orders 1 to 3 days late, those scored 2.4, against 3.5 when the survey came after arrival.

**The effect on repeat orders is small and uncertain.** Closing the whole gap would have won back about 13 customers out of the 2,646 late ones studied.

![Repeat rate after on-time and late first orders](reports/figures/repeat_rate.png)

| Check | Result for late vs on-time first orders |
|---|---|
| Simple gap at 180 days | -0.5 points (95% interval -0.9 to 0.0) |
| Logistic regression, 180 days | Odds ratio 0.77 (0.55 to 1.09), p = 0.14 |
| Cox model, all follow-up time | Hazard ratio 0.77 (0.61 to 0.97), p = 0.03 |

The regression adjusts for order value, month, state and category. The Cox model adjusts for order value and compares customers within the same month and state. They point the same way, but only one is statistically significant.

**Most late orders left the seller on time.** Sellers handed 72% of late orders to the carrier on time.

## What I'd recommend

1. Send the review survey after the parcel arrives, and test it on a random half of orders.
2. Set more realistic delivery dates where they are missed most, such as Rio de Janeiro (12% late, against 4% in São Paulo).
3. Chase sellers who hand over late. Matching the other sellers would avoid up to about 1,350 late orders.
4. Treat repeat orders as a separate problem. Faster delivery alone won't fix them.

## How the numbers are defined

- **Late:** delivered on a calendar day after the promised date.
- **Customer:** `customer_unique_id`. Olist's `customer_id` is new for every order, so using it would make every customer look like a one-time buyer.
- **Came back:** placed another order within 180 days *after* the first parcel arrived. Orders placed before it arrived can't be a reaction to the delivery.
- **Follow-up:** the repeat rate only includes customers delivered at least 180 days before 29 August 2018, when the data thins out.
- **Order totals:** items and reviews are summed to one row per order before joining, so revenue isn't double-counted.

## Limits

This is past data, not an experiment, so it shows links and can't prove causes. There is no data on costs, site visits or marketing.

## Run it yourself

Get the data first: see [`data/README.md`](data/README.md).

```bash
pip install -r requirements.txt
python src/build_db.py          # load the CSVs into DuckDB and build the tables
python src/analyze.py           # run the SQL and the statistical checks
python src/charts.py            # draw the figures
python src/build_dashboard.py   # build the dashboard
python src/build_summary.py     # build the PDF
python -m pytest                # check the table logic on a small made-up dataset
```

| Folder | Contents |
|---|---|
| `sql/` | Table building (`01`, `02`) and one query per question (`10` to `18`) |
| `src/` | Python scripts |
| `reports/` | Result tables, figures and the PDF |
| `dashboard/` | The HTML dashboard |
| `powerbi/` | Measures and steps for a Power BI version |

## Credit

Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0.
