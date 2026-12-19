"""End-to-end demo: generate -> ETL -> KPIs -> report files in output/."""
import os
from src.generate_sample_data import generate
from src import etl, kpis


def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    raw = generate()
    raw.to_csv("data/raw_sales.csv", index=False)
    print(f"1) Generated {len(raw):,} raw transactions")

    df = etl.run()
    print("2) ETL complete")

    print("\n3) Headline KPIs")
    for k, v in kpis.headline_kpis(df).items():
        print(f"   {k:20s} {v:,.2f}")

    trend = kpis.monthly_trend(df)
    trend.to_csv("output/monthly_trend.csv", index=False)
    print("\n4) Monthly trend (last 6 months) -> output/monthly_trend.csv")
    print(trend.tail(6).to_string(index=False))

    for dim in ["region", "category", "channel"]:
        b = kpis.breakdown(df, dim)
        b.to_csv(f"output/revenue_by_{dim}.csv")
        print(f"\nRevenue by {dim}:")
        print(b.to_string())

    print("\nTop products:")
    print(kpis.top_products(df).to_string())

    check = kpis.sql_kpi_check()
    assert abs(check["revenue"].sum() - df["revenue"].sum()) < 1.0, "SQL/pandas mismatch"
    print("\n5) SQL cross-check passed: warehouse totals match pandas KPIs.")


if __name__ == "__main__":
    main()
