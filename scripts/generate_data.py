"""
RetailVista demo data generator.

Produces a small star-schema dataset for a senior-level Power BI demo:
  - 6 dimension tables + 2 fact tables
  - ~60k sales order lines across 2023-01-01 .. 2025-12-31
  - Seasonality (Q4 holiday peak), YoY growth, weekend uplift, promo spikes
  - Monthly revenue targets by Category x Region (slightly stretched vs actuals)

Deterministic (fixed seed) so the data is reproducible.
Run:  python scripts/generate_data.py
Output: ../data/*.csv
"""

from __future__ import annotations
import os
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "data"))
os.makedirs(OUT, exist_ok=True)

START = pd.Timestamp("2023-01-01")
END = pd.Timestamp("2025-12-31")


# --------------------------------------------------------------------------
# Dim_Date
# --------------------------------------------------------------------------
def build_date():
    dates = pd.date_range(START, END, freq="D")
    df = pd.DataFrame({"Date": dates})
    df["DateKey"] = df["Date"].dt.strftime("%Y%m%d").astype(int)
    df["Year"] = df["Date"].dt.year
    df["Quarter"] = "Q" + df["Date"].dt.quarter.astype(str)
    df["QuarterNo"] = df["Date"].dt.quarter
    df["MonthNo"] = df["Date"].dt.month
    df["MonthName"] = df["Date"].dt.strftime("%b")
    df["MonthYear"] = df["Date"].dt.strftime("%b %Y")
    df["MonthYearSort"] = df["Year"] * 100 + df["MonthNo"]
    df["WeekOfYear"] = df["Date"].dt.isocalendar().week.astype(int)
    df["DayNo"] = df["Date"].dt.dayofweek  # Mon=0
    df["DayName"] = df["Date"].dt.strftime("%a")
    df["IsWeekend"] = df["DayNo"].isin([5, 6])
    # Fiscal year starting April
    df["FiscalYear"] = np.where(df["MonthNo"] >= 4, df["Year"], df["Year"] - 1)
    df["FiscalYearLabel"] = "FY" + (df["FiscalYear"] + 1).astype(str).str[-2:]
    return df


# --------------------------------------------------------------------------
# Dim_Product
# --------------------------------------------------------------------------
def build_product():
    catalog = {
        "Electronics": {
            "Smartphones": ["Aurora X1", "Aurora X1 Pro", "Nimbus 5", "Nimbus 5 Mini"],
            "Laptops": ["VoltBook 13", "VoltBook 15", "VoltBook Pro 16"],
            "Audio": ["EchoBuds", "EchoBuds Pro", "SoundWave Speaker", "StudioCans 700"],
            "Wearables": ["PulseWatch 2", "PulseWatch SE", "FitBand Active"],
        },
        "Home & Kitchen": {
            "Appliances": ["BrewMaster Coffee", "AirCrisp Fryer", "SwiftBlend Mixer"],
            "Cookware": ["TitanPan Set", "CeramaPot 5L", "ChefKnife Pro"],
            "Decor": ["LumaLamp", "WeaveThrow Blanket", "AromaDiffuser"],
        },
        "Apparel": {
            "Menswear": ["UrbanFlex Jacket", "CoreTee 3-Pack", "TrailJeans"],
            "Womenswear": ["AeroDress", "LuxeKnit Sweater", "CloudLegging"],
            "Footwear": ["StrideRunner", "TrekBoot", "GlideSlip-On"],
        },
        "Sports & Outdoors": {
            "Fitness": ["FlexMat Pro", "IronCore Dumbbell", "ResistKit"],
            "Outdoor": ["SummitTent 2P", "GlacierPack 45L", "TrailPole Set"],
            "Cycling": ["RoadRunner Bike", "TrailBlazer Bike", "AeroHelmet"],
        },
        "Beauty & Health": {
            "Skincare": ["GlowSerum", "HydraCream", "PureCleanser"],
            "Wellness": ["VitaBoost", "CalmTea Sampler", "SleepWell Drops"],
        },
    }
    brand_by_cat = {
        "Electronics": ["Voltique", "Nimbus", "Echo"],
        "Home & Kitchen": ["HearthCo", "ChefLine", "Luma"],
        "Apparel": ["UrbanThread", "AeroWear", "Stride"],
        "Sports & Outdoors": ["Summit", "IronCore", "TrailBlazer"],
        "Beauty & Health": ["PureGlow", "VitaLife"],
    }
    rows = []
    pk = 1
    for cat, subs in catalog.items():
        for sub, prods in subs.items():
            for name in prods:
                brand = rng.choice(brand_by_cat[cat])
                # price tiers by category (tuned so no single category dominates revenue)
                base = {
                    "Electronics": (80, 650),
                    "Home & Kitchen": (25, 300),
                    "Apparel": (18, 160),
                    "Sports & Outdoors": (20, 500),
                    "Beauty & Health": (8, 90),
                }[cat]
                list_price = round(float(rng.uniform(*base)), 2)
                margin = float(rng.uniform(0.30, 0.62))  # gross margin target
                cost = round(list_price * (1 - margin), 2)
                rows.append({
                    "ProductKey": pk,
                    "ProductName": name,
                    "Subcategory": sub,
                    "Category": cat,
                    "Brand": brand,
                    "ListPrice": list_price,
                    "StandardCost": cost,
                })
                pk += 1
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Dim_Store
# --------------------------------------------------------------------------
def build_store():
    data = [
        ("New York", "East", "USA", "Flagship"),
        ("Boston", "East", "USA", "Mall"),
        ("Miami", "East", "USA", "Outlet"),
        ("Chicago", "Central", "USA", "Flagship"),
        ("Dallas", "Central", "USA", "Mall"),
        ("Denver", "Central", "USA", "Outlet"),
        ("Los Angeles", "West", "USA", "Flagship"),
        ("Seattle", "West", "USA", "Mall"),
        ("San Francisco", "West", "USA", "Mall"),
        ("Toronto", "Canada", "Canada", "Flagship"),
        ("Vancouver", "Canada", "Canada", "Mall"),
        ("London", "Europe", "UK", "Flagship"),
        ("Manchester", "Europe", "UK", "Outlet"),
        ("Berlin", "Europe", "Germany", "Mall"),
    ]
    rows = []
    for i, (city, region, country, stype) in enumerate(data, start=1):
        open_year = int(rng.integers(2010, 2022))
        rows.append({
            "StoreKey": i,
            "StoreName": f"{city} {stype}",
            "StoreType": stype,
            "City": city,
            "Region": region,
            "Country": country,
            "OpenDate": pd.Timestamp(f"{open_year}-01-01").strftime("%Y-%m-%d"),
        })
    # Online pseudo-store
    rows.append({
        "StoreKey": len(data) + 1, "StoreName": "Online Store", "StoreType": "Online",
        "City": "Online", "Region": "Online", "Country": "Online",
        "OpenDate": "2012-01-01",
    })
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Dim_Customer
# --------------------------------------------------------------------------
def build_customer(n=2200):
    segments = np.array(["Consumer", "Corporate", "Small Business"])
    seg_p = [0.62, 0.20, 0.18]
    first = ["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Sam", "Jamie",
             "Avery", "Quinn", "Drew", "Cameron", "Reese", "Skyler", "Hayden", "Emerson",
             "Noah", "Olivia", "Liam", "Emma", "Mia", "Lucas", "Sophia", "Ethan"]
    last = ["Smith", "Johnson", "Lee", "Brown", "Garcia", "Patel", "Khan", "Nguyen",
            "Müller", "Rossi", "Dubois", "Silva", "Wang", "Kim", "Jones", "Wilson",
            "Andersen", "Costa", "Ivanov", "Schmidt"]
    cities = [("New York", "East", "USA"), ("Chicago", "Central", "USA"),
              ("Los Angeles", "West", "USA"), ("Toronto", "Canada", "Canada"),
              ("London", "Europe", "UK"), ("Berlin", "Europe", "Germany"),
              ("Seattle", "West", "USA"), ("Dallas", "Central", "USA"),
              ("Miami", "East", "USA"), ("Vancouver", "Canada", "Canada")]
    rows = []
    for i in range(1, n + 1):
        seg = rng.choice(segments, p=seg_p)
        gender = rng.choice(["Female", "Male"])
        age = int(np.clip(rng.normal(40, 13), 18, 80))
        if age < 25: band = "18-24"
        elif age < 35: band = "25-34"
        elif age < 45: band = "35-44"
        elif age < 55: band = "45-54"
        elif age < 65: band = "55-64"
        else: band = "65+"
        city, region, country = cities[int(rng.integers(0, len(cities)))]
        signup = START - pd.Timedelta(days=int(rng.integers(0, 1500)))
        rows.append({
            "CustomerKey": i,
            "CustomerName": f"{rng.choice(first)} {rng.choice(last)}",
            "Segment": str(seg),
            "Gender": gender,
            "Age": age,
            "AgeBand": band,
            "City": city,
            "Region": region,
            "Country": country,
            "SignupDate": signup.strftime("%Y-%m-%d"),
        })
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Dim_Promotion
# --------------------------------------------------------------------------
def build_promotion():
    rows = [
        (1, "No Promotion", "None", 0.00, "All Year"),
        (2, "New Year Clearance", "Clearance", 0.20, "Winter"),
        (3, "Spring Refresh", "Seasonal", 0.10, "Spring"),
        (4, "Summer Splash", "Seasonal", 0.15, "Summer"),
        (5, "Back to School", "Seasonal", 0.12, "Autumn"),
        (6, "Black Friday", "Flash", 0.30, "Holiday"),
        (7, "Cyber Monday", "Flash", 0.28, "Holiday"),
        (8, "Holiday Bundle", "Bundle", 0.18, "Holiday"),
        (9, "Loyalty Member", "Loyalty", 0.08, "All Year"),
        (10, "Email Exclusive", "Targeted", 0.10, "All Year"),
    ]
    return pd.DataFrame(rows, columns=["PromotionKey", "PromotionName", "PromotionType",
                                       "DiscountPct", "Season"])


# --------------------------------------------------------------------------
# Fact_Sales
# --------------------------------------------------------------------------
def seasonality_weight(d: pd.Timestamp) -> float:
    m = d.month
    # holiday Q4 peak, modest summer, January dip
    monthly = {1: 0.80, 2: 0.85, 3: 0.95, 4: 1.00, 5: 1.05, 6: 1.10,
               7: 1.05, 8: 1.00, 9: 1.02, 10: 1.10, 11: 1.45, 12: 1.65}[m]
    weekend = 1.18 if d.dayofweek >= 5 else 1.0
    return monthly * weekend


def pick_promotion(d: pd.Timestamp):
    m, day = d.month, d.day
    # Black Friday / Cyber Monday late Nov
    if m == 11 and day >= 24:
        return 6 if d.dayofweek != 0 else 7
    if m == 12:
        return 8
    if m == 1:
        return 2
    if m in (3, 4):
        return 3
    if m in (6, 7):
        return 4
    if m in (8, 9):
        return 5
    # otherwise mostly no promo, sometimes targeted/loyalty
    return int(rng.choice([1, 1, 1, 9, 10]))


def build_sales(dim_product, dim_customer, dim_store, dim_promo, target_rows=60000):
    prod = dim_product.set_index("ProductKey")
    promo_disc = dim_promo.set_index("PromotionKey")["DiscountPct"].to_dict()

    product_keys = dim_product["ProductKey"].to_numpy()
    # category popularity weights (more units of cheaper goods balances revenue)
    cat_weight = dim_product["Category"].map({
        "Electronics": 1.0, "Apparel": 2.6, "Home & Kitchen": 2.0,
        "Sports & Outdoors": 1.5, "Beauty & Health": 3.0,
    }).to_numpy()
    prod_p = cat_weight / cat_weight.sum()

    customer_keys = dim_customer["CustomerKey"].to_numpy()
    store_keys = dim_store["StoreKey"].to_numpy()
    online_key = int(dim_store.loc[dim_store["StoreType"] == "Online", "StoreKey"].iloc[0])

    days = pd.date_range(START, END, freq="D")
    # YoY growth factor: ~ +14%/yr compounded daily
    base_year = START.year
    weights = []
    for d in days:
        yrs = (d.year - base_year) + (d.dayofyear / 365.0)
        growth = (1.14) ** yrs
        weights.append(seasonality_weight(d) * growth)
    weights = np.array(weights)
    day_p = weights / weights.sum()

    # number of orders per day drawn to hit ~target_rows lines (avg ~1.8 lines/order)
    n_orders = int(target_rows / 1.8)
    order_days = rng.choice(len(days), size=n_orders, p=day_p)

    rows = []
    sk = 1
    for o in range(n_orders):
        d = days[order_days[o]]
        cust = int(rng.choice(customer_keys))
        # online share grows over time
        online_share = 0.32 + 0.04 * (d.year - base_year)
        if rng.random() < online_share:
            store = online_key
            channel = "Online"
        else:
            instore = store_keys[store_keys != online_key]
            store = int(rng.choice(instore))
            channel = "In-Store"
        promo = pick_promotion(d)
        disc = promo_disc.get(promo, 0.0)
        order_no = f"SO{d.strftime('%y%m%d')}{o:05d}"
        ship = d + pd.Timedelta(days=int(rng.integers(1, 6)))
        n_lines = int(rng.choice([1, 1, 2, 2, 2, 3, 3, 4, 5], ))
        chosen = rng.choice(product_keys, size=n_lines, replace=False, p=prod_p)
        for pkid in chosen:
            p = prod.loc[pkid]
            qty = int(rng.choice([1, 1, 1, 2, 2, 3, 4], ))
            # small per-sale price noise around list price
            unit_price = round(float(p["ListPrice"]) * float(rng.uniform(0.97, 1.03)), 2)
            unit_cost = round(float(p["StandardCost"]), 2)
            disc_amt = round(unit_price * qty * disc, 2)
            sales_amt = round(unit_price * qty - disc_amt, 2)
            cogs = round(unit_cost * qty, 2)
            rows.append({
                "SalesKey": sk,
                "OrderNumber": order_no,
                "OrderDate": d.strftime("%Y-%m-%d"),
                "ShipDate": ship.strftime("%Y-%m-%d"),
                "CustomerKey": cust,
                "ProductKey": int(pkid),
                "StoreKey": store,
                "PromotionKey": promo,
                "Channel": channel,
                "Quantity": qty,
                "UnitPrice": unit_price,
                "UnitCost": unit_cost,
                "DiscountAmount": disc_amt,
                "SalesAmount": sales_amt,
                "COGS": cogs,
            })
            sk += 1
    df = pd.DataFrame(rows)
    return df


# --------------------------------------------------------------------------
# Fact_Targets  (monthly target by Category x Region, stretched vs actual)
# --------------------------------------------------------------------------
def build_targets(fact_sales, dim_product, dim_store):
    fs = fact_sales.copy()
    fs["OrderDate"] = pd.to_datetime(fs["OrderDate"])
    fs = fs.merge(dim_product[["ProductKey", "Category"]], on="ProductKey", how="left")
    fs = fs.merge(dim_store[["StoreKey", "Region"]], on="StoreKey", how="left")
    fs["MonthStart"] = fs["OrderDate"].values.astype("datetime64[M]")
    grp = (fs.groupby(["MonthStart", "Category", "Region"])["SalesAmount"]
             .sum().reset_index())
    # target = actual * stretch (0.9 .. 1.18) so some beat / some miss
    stretch = rng.uniform(0.90, 1.18, size=len(grp))
    grp["TargetAmount"] = (grp["SalesAmount"] * stretch).round(0)
    grp["TargetMonth"] = grp["MonthStart"].dt.strftime("%Y-%m-%d")
    out = grp[["TargetMonth", "Category", "Region", "TargetAmount"]].copy()
    return out


def main():
    print("Building dimensions...")
    dim_date = build_date()
    dim_product = build_product()
    dim_store = build_store()
    dim_customer = build_customer()
    dim_promo = build_promotion()

    print("Building Fact_Sales (this is the big one)...")
    fact_sales = build_sales(dim_product, dim_customer, dim_store, dim_promo)

    print("Building Fact_Targets...")
    fact_targets = build_targets(fact_sales, dim_product, dim_store)

    files = {
        "Dim_Date.csv": dim_date,
        "Dim_Product.csv": dim_product,
        "Dim_Store.csv": dim_store,
        "Dim_Customer.csv": dim_customer,
        "Dim_Promotion.csv": dim_promo,
        "Fact_Sales.csv": fact_sales,
        "Fact_Targets.csv": fact_targets,
    }
    for name, df in files.items():
        path = os.path.join(OUT, name)
        df.to_csv(path, index=False, encoding="utf-8")
        print(f"  wrote {name:20s} {len(df):>8,} rows  ->  {path}")

    # quick sanity summary
    total_rev = fact_sales["SalesAmount"].sum()
    print("\nSummary")
    print(f"  Sales lines      : {len(fact_sales):,}")
    print(f"  Distinct orders  : {fact_sales['OrderNumber'].nunique():,}")
    print(f"  Total revenue    : ${total_rev:,.0f}")
    print(f"  Date range       : {fact_sales['OrderDate'].min()} .. {fact_sales['OrderDate'].max()}")
    print(f"  Products         : {len(dim_product)}")
    print(f"  Customers        : {len(dim_customer)}")
    print(f"  Stores           : {len(dim_store)}")


if __name__ == "__main__":
    main()
