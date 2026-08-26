import pandas as pd

# Load daily business metrics
df = pd.read_csv("data/daily_business_metrics.csv")

# Convert Date to datetime
df["Date"] = pd.to_datetime(df["Date"])

# Sort data by date
df = df.sort_values("Date")

# Calculate 7-day moving average
df["Revenue_7Day_Avg"] = (
    df["Revenue"]
    .rolling(window=7)
    .mean()
)

# Calculate percentage change from 7-day average
df["Revenue_Change_%"] = (
    (df["Revenue"] - df["Revenue_7Day_Avg"])
    / df["Revenue_7Day_Avg"]
) * 100

# Display results
print("\nRevenue Anomaly Analysis:")
print(
    df[
        [
            "Date",
            "Revenue",
            "Revenue_7Day_Avg",
            "Revenue_Change_%"
        ]
    ].tail(15)
)

# -----------------------------
# REVENUE ANOMALY FLAG
# -----------------------------

# Define anomaly threshold
threshold = 20

# Mark anomalies
df["Revenue_Anomaly"] = (
    df["Revenue_Change_%"].abs() > threshold
)

print("\nDetected Revenue Anomalies:")

print(
    df[
        df["Revenue_Anomaly"] == True
    ][
        [
            "Date",
            "Revenue",
            "Revenue_7Day_Avg",
            "Revenue_Change_%",
            "Revenue_Anomaly"
        ]
    ]
)

# -----------------------------
# Z-SCORE ANOMALY DETECTION
# -----------------------------

# Calculate rolling mean and rolling standard deviation
df["Revenue_Rolling_Mean"] = (
    df["Revenue"]
    .rolling(window=7)
    .mean()
)

df["Revenue_Rolling_Std"] = (
    df["Revenue"]
    .rolling(window=7)
    .std()
)

# Calculate Z-score
df["Revenue_ZScore"] = (
    (df["Revenue"] - df["Revenue_Rolling_Mean"])
    / df["Revenue_Rolling_Std"]
)

# Z-score threshold
z_threshold = 2

# Detect statistical anomalies
df["ZScore_Anomaly"] = (
    df["Revenue_ZScore"].abs() > z_threshold
)

print("\nZ-Score Anomalies:")

print(
    df[
        df["ZScore_Anomaly"] == True
    ][
        [
            "Date",
            "Revenue",
            "Revenue_ZScore",
            "ZScore_Anomaly"
        ]
    ]
)

# -----------------------------
# MULTI-METRIC ANOMALY DETECTION
# -----------------------------

metrics = [
    "Revenue",
    "Orders",
    "Quantity",
    "Cancellation_Rate",
    "AOV"
]

# Calculate 7-day moving average and percentage change
for metric in metrics:

    df[f"{metric}_7Day_Avg"] = (
        df[metric]
        .rolling(window=7)
        .mean()
    )

    df[f"{metric}_Change_%"] = (
        (df[metric] - df[f"{metric}_7Day_Avg"])
        / df[f"{metric}_7Day_Avg"]
    ) * 100

    # Mark anomaly if change is greater than 20%
    df[f"{metric}_Anomaly"] = (
        df[f"{metric}_Change_%"].abs() > 20
    )

# Count anomalies for each date
anomaly_columns = [
    f"{metric}_Anomaly"
    for metric in metrics
]

df["Anomaly_Count"] = df[anomaly_columns].sum(axis=1)

# Overall business anomaly
df["Business_Anomaly"] = (
    df["Anomaly_Count"] >= 2
)

print("\nBusiness Anomalies:")

print(
    df[
        df["Business_Anomaly"] == True
    ][
        [
            "Date",
            "Revenue",
            "Orders",
            "Quantity",
            "Cancellation_Rate",
            "AOV",
            "Anomaly_Count"
        ]
    ]
)

# -----------------------------
# ANOMALY SEVERITY
# -----------------------------

def get_severity(count):
    if count == 0:
        return "Normal"
    elif count == 1:
        return "Medium"
    elif count <= 3:
        return "High"
    else:
        return "Critical"


df["Severity"] = df["Anomaly_Count"].apply(get_severity)

print("\nAnomaly Severity:")

print(
    df[
        df["Business_Anomaly"] == True
    ][
        [
            "Date",
            "Anomaly_Count",
            "Severity"
        ]
    ]
)