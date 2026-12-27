
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

print("Loading raw dataset...")
orders = pd.read_csv(DATA_DIR / "orders.csv")

initial_count = len(orders)

# 1. Convert timestamps to Indian Standard Time
print("Converting timestamps...")

timestamps = orders["created_at"].astype(str).str.strip()
utc_mask = timestamps.str.endswith("Z", na=False)

orders["created_ist"] = pd.NaT

# UTC timestamps: convert to IST
orders.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(
        timestamps[utc_mask],
        format="mixed",
        utc=True,
        errors="coerce"
    )
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

# Non-UTC timestamps: assume they are already in IST
orders.loc[~utc_mask, "created_ist"] = pd.to_datetime(
    timestamps[~utc_mask],
    format="mixed",
    errors="coerce"
)

# 2. Standardise city names
city_mapping = {
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

# 3. Remove rows with invalid timestamps or cities
orders = orders.dropna(subset=["created_ist", "city"])

# 4. Identify test orders
orders["is_test"] = (
    orders["is_test"]
    .astype(str)
    .str.lower()
    .isin(["true", "1", "yes"])
)

orders = orders[~orders["is_test"]].copy()

# 5. Separate refund records
refunds = orders[orders["status"] == "REFUNDED"].copy()
regular = orders[orders["status"] != "REFUNDED"].copy()

# Remove duplicate refund records
refunds = refunds.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

# Link refund IDs to their original order IDs
refunds["base_order_id"] = refunds["order_id"].str.replace(
    r"-R$",
    "",
    regex=True
)

refunds["gmv"] = pd.to_numeric(
    refunds["gmv"],
    errors="coerce"
).fillna(0)

# Refund amounts are negative
refund_summary = (
    refunds.groupby("base_order_id")["gmv"]
    .sum()
    .rename("refund_gmv")
)

# 6. Remove duplicate regular order records
regular = regular.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

# 7. Keep delivered orders only
delivered = regular[
    regular["status"] == "DELIVERED"
].copy()

# 8. Attach refunds to original orders
delivered = delivered.merge(
    refund_summary,
    left_on="order_id",
    right_index=True,
    how="left"
)

delivered["refund_gmv"] = delivered["refund_gmv"].fillna(0)

# 9. Calculate net GMV
delivered["net_gmv"] = (
    delivered["gmv"] + delivered["refund_gmv"]
)

# 10. Create time-based columns
delivered["hour"] = delivered["created_ist"].dt.hour

delivered["day_type"] = delivered["hour"].apply(
    lambda h: "Night" if h < 4 else "Day"
)

launch_date = pd.Timestamp("2026-09-28")

delivered["since_launch"] = (
    delivered["created_ist"] >= launch_date
)

# 11. Save cleaned dataset
output_file = DATA_DIR / "clean_delivered.csv"

delivered.to_csv(output_file, index=False)

# 12. Display cleaning summary
print("\n" + "=" * 45)
print("DATA CLEANING SUMMARY")
print("=" * 45)

print("Original rows:", initial_count)
print("Clean delivered orders:", len(delivered))
print("Duplicate regular orders removed:",
      regular["order_id"].duplicated().sum())
print("Unique refund records:", len(refunds))
print("Night orders:", (delivered["hour"] < 4).sum())
print("Day orders:", (delivered["hour"] >= 4).sum())

print("\nCity distribution:")
print(delivered["city"].value_counts())

print("\nSaved cleaned dataset to:")
print(output_file)

print("\nData cleaning completed!")
