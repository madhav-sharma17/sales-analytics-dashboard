"""KPI calculations + trend analysis, mirrored in SQL and Power BI DAX.

The same KPI definitions live in three places on purpose:
  - here (pandas) for the Python report
  - sql/queries.sql for ad-hoc SQL analysis
  - docs/power_bi_dax.md as DAX measures for the Power BI dashboard
"""
import sqlite3
import pandas as pd


def headline_kpis(df: pd.DataFrame) -> dict:
    return {
        "total_revenue": df["revenue"].sum(),
        "total_profit": df["profit"].sum(),
        "profit_margin_%": 100 * df["profit"].sum() / df["revenue"].sum(),
        "total_orders": df["order_id"].nunique(),
        "avg_order_value": df["revenue"].sum() / df["order_id"].nunique(),
        "units_sold": int(df["quantity"].sum()),
        "unique_customers": df["customer_id"].nunique(),
        "avg_discount_%": 100 * df["discount"].mean(),
    }


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    m = (df.set_index("order_date").resample("M")
           .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"))
           .reset_index())
    m["revenue_mom_%"] = m["revenue"].pct_change() * 100
    m["revenue_3m_avg"] = m["revenue"].rolling(3).mean()  # smooths seasonality
    return m


def breakdown(df: pd.DataFrame, by: str) -> pd.DataFrame:
    out = (df.groupby(by)
             .agg(revenue=("revenue", "sum"), profit=("profit", "sum"),
                  orders=("order_id", "nunique"))
             .sort_values("revenue", ascending=False))
    out["revenue_share_%"] = 100 * out["revenue"] / out["revenue"].sum()
    out["margin_%"] = 100 * out["profit"] / out["revenue"]
    return out.round(2)


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return breakdown(df, "product").head(n)


def sql_kpi_check(db_path: str = "data/sales.db") -> pd.DataFrame:
    """Cross-check pandas KPIs against SQL on the loaded warehouse."""
    q = """
    SELECT strftime('%Y-%m', order_date) AS month,
           COUNT(DISTINCT order_id)      AS orders,
           ROUND(SUM(revenue), 2)        AS revenue,
           ROUND(SUM(profit), 2)         AS profit
    FROM fact_sales GROUP BY month ORDER BY month
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql(q, conn)
