import os
import time

import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_CSV = os.path.join(BASE_DIR, "retail_sales.csv")
CLEANED_CSV = os.path.join(BASE_DIR, "cleaned_sales.csv")


# ---------------------------------------------------------------------------
# 1. Load the dataset into a Pandas DataFrame
# ---------------------------------------------------------------------------
df = pd.read_csv(DATA_CSV)

print("=== 1. DATASET LOADED ===")
print(df.to_string(index=False))


# ---------------------------------------------------------------------------
# 2. Inspect its structure
# ---------------------------------------------------------------------------
print("\n=== 2. STRUCTURE ===")
print("Shape (rows, columns):", df.shape)
print("\nColumns / data types:")
print(df.dtypes)
print("\nFirst 5 rows:")
print(df.head())
print("\nSummary statistics:")
print(df.describe(include="all"))
print("\nMissing value count per column:")
print(df.isna().sum())


# ---------------------------------------------------------------------------
# 3. Handle incorrect data types, missing values and duplicates
# ---------------------------------------------------------------------------
print("\n=== 3. DATA CLEANING ===")

# (a) Incorrect data types -> coerce to numeric / datetime
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["date"] = pd.to_datetime(df["date"], errors="coerce")
print("Converted 'quantity' and 'unit_price' to numbers and 'date' to datetime.")

# (b) Missing values -> fill numeric columns with their median
quantity_median = df["quantity"].median()
price_median = df["unit_price"].median()
df["quantity"] = df["quantity"].fillna(quantity_median).astype(int)
df["unit_price"] = df["unit_price"].fillna(price_median)
print("Filled missing quantities with median =", quantity_median)
print("Filled missing prices with median =", price_median)

# Rows with an invalid date cannot be used for date-based analysis -> drop them
invalid_dates = df["date"].isna().sum()
df = df.dropna(subset=["date"])
print("Dropped {} row(s) with invalid dates.".format(invalid_dates))

# (c) Duplicates -> remove repeated rows
before = len(df)
df = df.drop_duplicates().reset_index(drop=True)
print("Removed {} duplicate row(s).".format(before - len(df)))

# Add a derived column used by the manipulation steps below
df["total_amount"] = df["quantity"] * df["unit_price"]

print("\nCleaned data:")
print(df.to_string(index=False))
print("\nMissing values after cleaning:", int(df.isna().sum().sum()))
print("Duplicate rows after cleaning:", int(df.duplicated().sum()))

# Save the cleaned dataset for reference
df.to_csv(CLEANED_CSV, index=False)
print("Cleaned data written to", CLEANED_CSV)


# ---------------------------------------------------------------------------
# 4. Filter, sort, group and aggregate
# ---------------------------------------------------------------------------
print("\n=== 4. DATA MANIPULATION ===")

# Filter: high-quantity orders from the North region
filtered = df[(df["region"] == "North") & (df["quantity"] > 1)]
print("\n-- Filter (region = North and quantity > 1) --")
print(filtered[["order_id", "product", "quantity", "total_amount"]].to_string(index=False))

# Sort: most valuable orders first
sorted_df = df.sort_values("total_amount", ascending=False)
print("\n-- Sort (top 5 orders by total_amount) --")
print(sorted_df[["order_id", "product", "total_amount"]].head().to_string(index=False))

# Group and aggregate: sales per category
category_summary = (
    df.groupby("category")
      .agg(
          orders=("order_id", "count"),
          total_units=("quantity", "sum"),
          total_revenue=("total_amount", "sum"),
          avg_order_value=("total_amount", "mean"),
      )
      .round(2)
      .sort_values("total_revenue", ascending=False)
)
print("\n-- Group by category and aggregate --")
print(category_summary)

# Group and aggregate: sales per region
region_summary = df.groupby("region")["total_amount"].agg(["sum", "mean", "count"]).round(2)
print("\n-- Group by region and aggregate --")
print(region_summary)


# ---------------------------------------------------------------------------
# 5. NumPy vectorised calculation vs equivalent Python loop
# ---------------------------------------------------------------------------
print("\n=== 5. NUMPY VECTORISATION vs PYTHON LOOP ===")

quantity = df["quantity"].to_numpy()        # NumPy array
price = df["unit_price"].to_numpy()         # NumPy array

# Repeat the calculation many times so the timing difference is measurable
REPEATS = 100_000

# (a) NumPy vectorised calculation
start = time.perf_counter()
for _ in range(REPEATS):
    vectorised_totals = quantity * price
numpy_time = time.perf_counter() - start

# (b) Equivalent plain-Python loop
q_list, p_list = quantity.tolist(), price.tolist()
start = time.perf_counter()
for _ in range(REPEATS):
    loop_totals = []
    for q, p in zip(q_list, p_list):
        loop_totals.append(q * p)
loop_time = time.perf_counter() - start

print("NumPy vectorised result (first 5):", vectorised_totals[:5].tolist())
print("Python loop result     (first 5):", loop_totals[:5])
print("Results match:", np.allclose(vectorised_totals, loop_totals))
print("Each calculation repeated {} times".format(REPEATS))
print("NumPy vectorised time: {:.6f} s".format(numpy_time))
print("Python loop time:      {:.6f} s".format(loop_time))
print("Speed-up: {:.1f}x".format(loop_time / numpy_time if numpy_time else 0))
