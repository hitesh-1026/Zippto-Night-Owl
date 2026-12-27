
from pathlib import Path
import pandas as pd

# Get project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load dataset
orders = pd.read_csv(DATA_DIR / "orders.csv")

print("=" * 50)
print("       ZIPTTO NIGHT OWL - DATA VERIFICATION")
print("=" * 50)

print("\nTotal records:", len(orders))

print("\nDataset columns:")
print(orders.columns.tolist())

print("\nFirst 5 records:")
print(orders.head())

print("\nMissing values:")
print(orders.isnull().sum())

print("\nOrder status distribution:")
print(orders["status"].value_counts())

print("\nVerification completed!")
