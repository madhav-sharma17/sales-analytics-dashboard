"""Generate a realistic synthetic sales dataset (10,000+ transactions).

The original project data was business data, so this repo ships a generator
that produces a dataset with the same shape: orders across regions, product
categories, channels and sales reps over two years, with a few deliberately
messy rows (duplicates, missing values, inconsistent casing) so the ETL
cleaning step has something real to do.
"""
import numpy as np
import pandas as pd

REGIONS = ["North", "South", "East", "West", "Central"]
CATEGORIES = {
    "Electronics": (["Laptop", "Smartphone", "Headphones", "Monitor", "Tablet"], (8000, 90000)),
    "Furniture": (["Office Chair", "Desk", "Bookshelf", "Sofa"], (3000, 45000)),
    "Office Supplies": (["Notebook Pack", "Printer Paper", "Pen Set", "Stapler"], (100, 2500)),
    "Clothing": (["T-Shirt", "Jacket", "Jeans", "Sneakers"], (500, 6000)),
    "Home & Kitchen": (["Mixer Grinder", "Air Fryer", "Cookware Set", "Lamp"], (800, 15000)),
}
CHANNELS = ["Online", "Retail Store", "Distributor", "Direct Sales"]
REPS = [f"Rep-{i:02d}" for i in range(1, 16)]


def generate(n_rows: int = 12000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    # Seasonal weights: festive bump Oct-Nov, dip in Feb
    weights = np.array([1.6 if d.month in (10, 11) else 0.7 if d.month == 2 else 1.0 for d in dates])
    weights = weights / weights.sum()

    cats = list(CATEGORIES)
    rows = []
    for i in range(n_rows):
        cat = cats[rng.integers(len(cats))]
        products, (lo, hi) = CATEGORIES[cat]
        qty = int(rng.integers(1, 12))
        unit_price = round(float(rng.uniform(lo, hi)), 2)
        discount = float(rng.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20]))
        rows.append({
            "order_id": f"ORD-{100000 + i}",
            "order_date": rng.choice(dates, p=weights),
            "region": rng.choice(REGIONS),
            "category": cat,
            "product": rng.choice(products),
            "channel": rng.choice(CHANNELS),
            "sales_rep": rng.choice(REPS),
            "quantity": qty,
            "unit_price": unit_price,
            "discount": discount,
            "customer_id": f"CUST-{rng.integers(1, 2500):04d}",
        })
    df = pd.DataFrame(rows)

    # Inject realistic mess for the ETL step to clean
    df.loc[rng.choice(df.index, 60, replace=False), "region"] = None
    df.loc[rng.choice(df.index, 40, replace=False), "discount"] = np.nan
    messy = rng.choice(df.index, 80, replace=False)
    df.loc[messy, "category"] = df.loc[messy, "category"].str.upper()
    df = pd.concat([df, df.sample(50, random_state=seed)], ignore_index=True)  # duplicates
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


if __name__ == "__main__":
    df = generate()
    df.to_csv("data/raw_sales.csv", index=False)
    print(f"Generated {len(df):,} raw transactions -> data/raw_sales.csv")
