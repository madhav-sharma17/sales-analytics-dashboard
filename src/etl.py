"""ETL pipeline: raw CSV -> cleaned, modelled tables in SQLite.

Extract : read raw transactions CSV
Transform: dedupe, fix casing, fill missing region/discount, derive
           revenue / profit-proxy columns, build date dimension
Load    : write fact_sales + dim_date to SQLite for SQL analysis / Power BI
"""
import sqlite3
import pandas as pd


def clean(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates(subset="order_id").copy()
    df["category"] = df["category"].str.strip().str.title()
    df["region"] = df["region"].fillna("Unknown").str.strip().str.title()
    df["discount"] = df["discount"].fillna(0.0)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df = df[(df["quantity"] > 0) & (df["unit_price"] > 0)]
    df["revenue"] = (df["quantity"] * df["unit_price"] * (1 - df["discount"])).round(2)
    # Cost assumed at 68% of list price -> simple gross-profit proxy for KPI work
    df["cost"] = (df["quantity"] * df["unit_price"] * 0.68).round(2)
    df["profit"] = (df["revenue"] - df["cost"]).round(2)
    print(f"Cleaned: {before:,} raw rows -> {len(df):,} rows "
          f"({before - len(df)} duplicates/invalid removed)")
    return df


def build_date_dim(df: pd.DataFrame) -> pd.DataFrame:
    dates = pd.date_range(df["order_date"].min(), df["order_date"].max(), freq="D")
    return pd.DataFrame({
        "date": dates,
        "year": dates.year,
        "quarter": dates.quarter,
        "month": dates.month,
        "month_name": dates.strftime("%b"),
        "year_month": dates.strftime("%Y-%m"),
        "day_of_week": dates.day_name(),
        "is_weekend": dates.dayofweek >= 5,
    })


def load(df: pd.DataFrame, db_path: str = "data/sales.db") -> None:
    with sqlite3.connect(db_path) as conn:
        df.to_sql("fact_sales", conn, if_exists="replace", index=False)
        build_date_dim(df).to_sql("dim_date", conn, if_exists="replace", index=False)
    print(f"Loaded fact_sales ({len(df):,} rows) + dim_date -> {db_path}")


def run(raw_csv: str = "data/raw_sales.csv", db_path: str = "data/sales.db") -> pd.DataFrame:
    df = clean(pd.read_csv(raw_csv))
    load(df, db_path)
    return df


if __name__ == "__main__":
    run()
