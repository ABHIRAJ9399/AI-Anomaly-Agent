import pandas as pd

# Load Amazon sales data
df = pd.read_csv("data/Amazon_sale_Report.csv")

# Dataset size
print("Dataset Shape:")
print(df.shape)

# First 5 rows
print("\nFirst 5 Rows:")
print(df.head())

# Column names
print("\nColumn Names:")
print(df.columns.tolist())

# Dataset information
print("\nDataset Information:")
df.info()

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate rows
print("\nDuplicate Rows:")
print(df.duplicated().sum())

# -----------------------------
# DATA CLEANING
# -----------------------------

# Remove unnecessary columns
df = df.drop(columns=["index", "Unnamed: 22"])

# Convert Date to datetime
df["Date"] = pd.to_datetime(df["Date"])

# Clean column names
df.columns = df.columns.str.strip()

print("\nColumns after cleaning:")
print(df.columns.tolist())

print("\nData types after cleaning:")
print(df.dtypes)

print("\nMissing values after removing unnecessary columns:")
print(df.isnull().sum())

print("\nOrder Status:")
print(df["Status"].value_counts())

print("\nMissing Amount by Status:")
print(df[df["Amount"].isnull()]["Status"].value_counts())

# -----------------------------
# BASIC BUSINESS METRICS
# -----------------------------

# Revenue from orders where Amount is available
revenue = df["Amount"].sum()

print("\nTotal Revenue:")
print(revenue)

# Total number of orders
total_orders = df["Order ID"].nunique()

print("\nTotal Orders:")
print(total_orders)

# Total quantity sold
total_quantity = df["Qty"].sum()

print("\nTotal Quantity:")
print(total_quantity)

# Cancelled orders
cancelled_orders = (df["Status"] == "Cancelled").sum()

print("\nCancelled Orders:")
print(cancelled_orders)

# Cancellation rate
cancellation_rate = (cancelled_orders / total_orders) * 100

print("\nCancellation Rate:")
print(cancellation_rate)

# -----------------------------
# DAILY BUSINESS METRICS
# -----------------------------

# Create a copy for analysis
daily_df = df.copy()

# Create cancelled order flag
daily_df["is_cancelled"] = (
    daily_df["Status"] == "Cancelled"
).astype(int)

# Daily metrics
daily_metrics = daily_df.groupby("Date").agg(
    Revenue=("Amount", "sum"),
    Orders=("Order ID", "nunique"),
    Quantity=("Qty", "sum"),
    Cancelled_Orders=("is_cancelled", "sum")
).reset_index()

# Calculate cancellation rate
daily_metrics["Cancellation_Rate"] = (
    daily_metrics["Cancelled_Orders"]
    / daily_metrics["Orders"]
) * 100

# Calculate Average Order Value
daily_metrics["AOV"] = (
    daily_metrics["Revenue"]
    / daily_metrics["Orders"]
)

# Display daily metrics
print("\nDaily Metrics:")
print(daily_metrics.head(10))

print("\nDaily Metrics Shape:")
print(daily_metrics.shape)


# -----------------------------
# SAVE CLEANED DAILY DATA
# -----------------------------

daily_metrics.to_csv(
    "data/daily_business_metrics.csv",
    index=False
)

print("\nDaily business metrics saved successfully!")