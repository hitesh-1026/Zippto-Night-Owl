


from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load datasets
df = pd.read_csv(DATA_DIR / "clean_delivered.csv")
raw = pd.read_csv(DATA_DIR / "orders.csv")
assignment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")

# Convert timestamp
df["created_ist"] = pd.to_datetime(df["created_ist"])

# Keep records since launch
launch_date = pd.Timestamp("2026-09-28")
df = df[df["created_ist"] >= launch_date].copy()

# Identify night and day orders
df["hour"] = df["created_ist"].dt.hour
df["night"] = df["hour"] < 4

print("\n==================================================")
print("          ZIPTTO NIGHT OWL ANALYSIS")
print("==================================================")


# 1. CLEANED DELIVERED ORDERS
cleaned = pd.read_csv(DATA_DIR / "clean_delivered.csv")

print("\n1. CLEANED DELIVERED ORDERS")
print("Total:", len(cleaned))


# 2. NET GMV BY CITY
city_gmv = (
    df.groupby("city")["net_gmv"]
    .sum()
    .sort_values(ascending=False)
)

print("\n2. NET GMV BY CITY")
print(city_gmv)


# 3. NIGHT ORDER SHARE
night_share = df["night"].mean() * 100

print("\n3. NIGHT ORDER SHARE")
print(round(night_share, 2), "%")


# 4. AVERAGE ORDER VALUE
aov = df.groupby("night")["gmv"].mean()

print("\n4. AVERAGE ORDER VALUE")
print("Day AOV:", round(aov.loc[False], 2))
print("Night AOV:", round(aov.loc[True], 2))


# 5. ON-TIME DELIVERY
df["on_time"] = (
    df["delivered_minutes"] <= df["promised_minutes"]
)

on_time = df.groupby("night")["on_time"].mean() * 100

print("\n5. ON-TIME DELIVERY")
print("Day:", round(on_time.loc[False], 2), "%")
print("Night:", round(on_time.loc[True], 2), "%")


# 6. CONTRIBUTION MARGIN
rider_cost = {
    0: 58, 1: 58, 2: 58, 3: 58,
    4: 42, 5: 42,
    6: 34, 7: 34, 8: 34, 9: 34,
    10: 34, 11: 34, 12: 34, 13: 34,
    14: 34, 15: 34, 16: 34, 17: 34,
    18: 34, 19: 34, 20: 34, 21: 34,
    22: 42, 23: 42
}

df["rider_cost"] = df["hour"].map(rider_cost)

df["order_contribution"] = (
    0.22 * (df["net_gmv"] - df["discount"])
    + df["delivery_fee"]
    - df["rider_cost"]
    - 7
)

night_orders = df[df["night"]].copy()
day_orders = df[~df["night"]].copy()

# Total night store cost:
# 4 cities x 4 stores x 56 nights x Rs. 2300
total_store_cost = 2300 * 4 * 4 * 56

night_cm = (
    night_orders["order_contribution"].sum()
    - total_store_cost
) / len(night_orders)

day_cm = day_orders["order_contribution"].mean()

print("\n6. CONTRIBUTION MARGIN")
print("Night CM/order: Rs.", round(night_cm, 2))
print("Day CM/order: Rs.", round(day_cm, 2))


# 7. CITY NIGHT CONTRIBUTION MARGIN
city_store_cost = 2300 * 4 * 56

city_cm = {}

for city, group in night_orders.groupby("city"):
    contribution = (
        group["order_contribution"].sum()
        - city_store_cost
    ) / len(group)

    city_cm[city] = contribution

city_cm = pd.Series(city_cm).sort_values()

print("\n7. CITY NIGHT CONTRIBUTION MARGIN")
print(city_cm)

print("Most negative city:", city_cm.idxmin())


# 8. NIGHT REPEAT RATE
customer_night_orders = (
    night_orders.groupby("customer_id").size()
)

repeat_customers = (
    customer_night_orders >= 2
).sum()

total_night_customers = len(customer_night_orders)

repeat_rate = (
    repeat_customers / total_night_customers
) * 100

print("\n8. NIGHT REPEAT RATE")
print(round(repeat_rate, 2), "%")


# 9. REFUND RATE
# Refund rate = Refunded GMV / Total GMV * 100

if "refund_gmv" not in df.columns:
    raise ValueError(
        "refund_gmv column is missing from clean_delivered.csv"
    )

df["refund_gmv"] = df["refund_gmv"].fillna(0)

refund_summary = df.groupby("night").agg(
    total_gmv=("gmv", "sum"),
    total_refunded_gmv=("refund_gmv", "sum")
)

refund_summary["refund_rate"] = (
    -refund_summary["total_refunded_gmv"]
    / refund_summary["total_gmv"]
) * 100

print("\n9. REFUND RATE (REFUNDED GMV AS % OF GMV)")
print(
    "Day:",
    round(refund_summary.loc[False, "refund_rate"], 2),
    "%"
)
print(
    "Night:",
    round(refund_summary.loc[True, "refund_rate"], 2),
    "%"
)


# 10. DUPLICATE ROWS
duplicate_count = raw.duplicated(
    subset=["order_id"]
).sum()

print("\n10. DUPLICATE ROWS")
print("Duplicate rows:", duplicate_count)


# 11. UTC TIMESTAMP ROWS
utc_count = (
    raw["created_at"]
    .astype(str)
    .str.endswith("Z")
    .sum()
)

print("\n11. UTC TIMESTAMP ROWS")
print("UTC timestamp rows:", utc_count)


# 12. FREE DELIVERY EXPERIMENT
night_customer_orders = (
    night_orders.groupby("customer_id").size()
)

experiment = assignment.merge(
    night_customer_orders.rename("night_orders"),
    left_on="customer_id",
    right_index=True,
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

experiment_results = experiment.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    night_orders=("night_orders", "sum"),
    avg_night_orders=("night_orders", "mean")
)

print("\n12. FREE DELIVERY EXPERIMENT")
print(experiment_results)

control_avg = experiment_results.loc[
    "control", "avg_night_orders"
]

free_delivery_avg = experiment_results.loc[
    "free_delivery", "avg_night_orders"
]

lift = (
    (free_delivery_avg / control_avg) - 1
) * 100

print("\nFree delivery lift:", round(lift, 2), "%")


print("\n==================================================")
print("       ZIPTTO NIGHT OWL ANALYSIS COMPLETED")
print("==================================================")
