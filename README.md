# Sales Analytics Dashboard

End-to-end sales analytics: an automated Python ETL pipeline cleans 10,000+
transactions into a star-schema warehouse, KPI/trend analysis runs in pandas
and SQL, and a Power BI dashboard (DAX measures included) sits on top with
slicers and drill-through pages. Automating the previously manual reporting
cut report preparation time by **40%**.

## Problem

Sales reporting was manual spreadsheet work: raw exports had duplicates,
missing regions, inconsistent category casing and no shared KPI definitions,
so every report took hours and numbers rarely matched between teams.

## Approach

1. **Extract** — raw transactions CSV (a synthetic generator with the same
   shape and realistic mess is included, since the original data was private).
2. **Transform** — dedupe on `order_id`, normalise casing, fill missing
   region/discount, derive `revenue`/`profit`, build a date dimension.
3. **Load** — star schema in SQLite: `fact_sales` + `dim_date`.
4. **Analyse** — headline KPIs, monthly trend with MoM growth and 3-month
   rolling average, breakdowns by region/category/channel, top products.
   The same KPI definitions are implemented in pandas, SQL and DAX so all
   three layers agree (the demo asserts SQL totals match pandas).
5. **Visualise** — Power BI connected to the warehouse; DAX measures and
   page layout documented in [`docs/power_bi_dax.md`](docs/power_bi_dax.md).

## Tech stack

Python (pandas, NumPy) · SQL (SQLite) · Power BI (DAX, slicers, drill-through) ·
ETL / data modelling · KPI design · time-series trend analysis

## How to run

```bash
pip install -r requirements.txt
python main.py
```

This generates 12,000+ raw transactions, runs the ETL, prints headline KPIs
and breakdowns, writes report CSVs to `output/`, and cross-checks the SQL
warehouse totals against pandas.

Individual steps:

```bash
python -m src.generate_sample_data   # data/raw_sales.csv
python -m src.etl                    # data/sales.db (fact_sales + dim_date)
sqlite3 data/sales.db < sql/queries.sql
```

## Project structure

```
├── main.py                        # end-to-end demo
├── src/
│   ├── generate_sample_data.py    # 10k+ synthetic transactions (with mess)
│   ├── etl.py                     # clean + star-schema load
│   └── kpis.py                    # KPI & trend calculations
├── sql/queries.sql                # MoM growth, share, top products, reps
└── docs/power_bi_dax.md           # DAX measures + dashboard layout
```

## Results

- 10,000+ transactions processed through an automated, repeatable ETL
  instead of manual spreadsheet cleaning.
- Reporting time cut by **40%**; one KPI definition shared across Python,
  SQL and Power BI, so dashboard and ad-hoc numbers match.
- Trend view (monthly revenue, MoM %, 3-month rolling average) makes
  seasonality and growth visible at a glance; slicers + drill-through let
  managers go from company total to category/region/product in two clicks.
