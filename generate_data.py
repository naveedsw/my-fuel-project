"""Creates made-up fuel station data for a dbt and Power BI practice project.
All stations, prices and sales are fictional. Run: python generate_data.py"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
out = Path(__file__).parent / "data"
out.mkdir(exist_ok=True)

stations = pd.DataFrame([
    ("ST01", "Canal Road", "Lahore", "Punjab", 1.30), ("ST02", "Ring Road", "Lahore", "Punjab", 1.15),
    ("ST03", "Multan Road", "Lahore", "Punjab", 1.00), ("ST04", "GT Road", "Gujranwala", "Punjab", 0.95),
    ("ST05", "Susan Road", "Faisalabad", "Punjab", 0.90), ("ST06", "Bypass", "Multan", "Punjab", 0.85),
    ("ST07", "Expressway", "Islamabad", "Islamabad", 1.20), ("ST08", "Shahrah", "Karachi", "Sindh", 1.25),
    ("ST09", "Highway", "Hyderabad", "Sindh", 0.75), ("ST10", "Main Road", "Peshawar", "KPK", 0.80),
], columns=["station_code", "station_name", "city", "province", "size"])
products = pd.DataFrame([("P1", "Petrol", 5200, 250.0), ("P2", "Diesel", 3800, 262.0),
                         ("P3", "Hi-Octane", 600, 310.0)], columns=["product_code", "product", "base", "price"])
dates = pd.date_range("2025-01-01", "2026-11-30")

# one price per product for each half month, the same at every station
half = pd.Series([f"{d:%Y-%m}-{1 if d.day <= 15 else 2}" for d in dates], index=dates)
price = {p.product: dict(zip(half.unique(), (p.price + np.cumsum(rng.normal(0.4, 2.5, half.nunique()))).round(2)))
         for p in products.itertuples()}

rows = []
for s in stations.itertuples():
    for p in products.itertuples():
        base = p.base * s.size
        stock = round(base * 5)
        for i, d in enumerate(dates):
            season = 1 + 0.06 * np.sin(2 * np.pi * (d.month - 3) / 12)
            week = 1.10 if d.dayofweek in (4, 5) else 0.97
            sold = base * season * week * (1 + 0.05 * i / 365) * rng.normal(1, 0.06)
            if s.station_code == "ST05" and d >= pd.Timestamp("2026-07-01"):
                sold *= 0.72                                   # planted: sales fall
            sold = round(sold)
            received = round(base * 6) if stock - sold < base * 2 else 0
            variance = rng.normal(0, 0.0015) * sold
            if s.station_code == "ST09" and p.product == "Diesel" and d >= pd.Timestamp("2026-08-01"):
                variance -= 0.018 * sold                       # planted: diesel goes missing
            closing = round(stock + received - sold + variance)
            pr = price[p.product][half[d]]
            rows.append((d, s.station_code, p.product, stock, received, sold, closing, pr, round(sold * pr, 2)))
            stock = closing
sales = pd.DataFrame(rows, columns=["date", "station_code", "product", "opening_litres", "received_litres",
                                    "sold_litres", "closing_litres", "price_per_litre", "sales_amount"])

# monthly targets: last year's shape is unknown, so use base size plus 3 percent
m = sales.assign(month=sales.date.dt.to_period("M").dt.to_timestamp()).merge(stations[["station_code", "size"]]).merge(products[["product", "base"]])
targets = m.groupby(["month", "station_code", "product"]).agg(days=("date", "nunique"), size=("size", "first"), base=("base", "first")).reset_index()
targets["target_litres"] = (targets.days * targets["size"] * targets.base * 1.03).round(-2).astype(int)

# add realistic mistakes to the raw file
raw = sales.copy()
raw["date"] = raw.date.dt.strftime("%Y-%m-%d")
raw["sales_amount"] = raw.sales_amount.astype(object)
raw.loc[rng.choice(raw.index, 150, False), "sales_amount"] = ""
for i in rng.choice(raw.index, 900, False):
    raw.at[i, "station_code"] = rng.choice([raw.at[i, "station_code"].lower(), " " + raw.at[i, "station_code"] + " "])
other = {"Petrol": ["PETROL", "PMG"], "Diesel": ["diesel ", "HSD"], "Hi-Octane": ["HI-OCTANE", "HOBC"]}
for i in rng.choice(raw.index, 1200, False):
    raw.at[i, "product"] = rng.choice(other[raw.at[i, "product"]])
raw = pd.concat([raw, raw.sample(60, random_state=1)]).sort_values(["date"], kind="stable")

raw.to_csv(out / "daily_sales.csv", index=False)
stations.drop(columns="size").to_csv(out / "stations.csv", index=False)
products[["product_code", "product"]].to_csv(out / "products.csv", index=False)
targets[["month", "station_code", "product", "target_litres"]].to_csv(out / "monthly_targets.csv", index=False)
print(len(raw), "raw rows,", len(sales), "clean rows")
