import pandas as pd

# Load daily business metrics
df = pd.read_csv("data/daily_business_metrics.csv")

# Convert Date
df["Date"] = pd.to_datetime(df["Date"])

# Sort by date
df = df.sort_values("Date").reset_index(drop=True)

# Metrics to monitor
metrics = [
    "Revenue",
    "Orders",
    "Quantity",
    "Cancellation_Rate",
    "AOV"
]

# Calculate 7-day baseline and percentage change
for metric in metrics:

    df[f"{metric}_7Day_Avg"] = (
        df[metric].rolling(window=7).mean()
    )

    df[f"{metric}_Change_%"] = (
        (df[metric] - df[f"{metric}_7Day_Avg"])
        / df[f"{metric}_7Day_Avg"]
    ) * 100

# Create anomaly flags
for metric in metrics:

    df[f"{metric}_Anomaly"] = (
        df[f"{metric}_Change_%"].abs() > 20
    )


# Find business anomalies
anomaly_columns = [
    f"{metric}_Anomaly"
    for metric in metrics
]

df["Anomaly_Count"] = (
    df[anomaly_columns].sum(axis=1)
)

business_anomalies = df[
    df["Anomaly_Count"] >= 2
]


# --------------------------------
# GENERATE BUSINESS SUMMARY
# --------------------------------

for _, row in business_anomalies.iterrows():

    print("\n" + "=" * 60)

    print(f"DATE: {row['Date'].date()}")

    print(f"ANOMALIES DETECTED: {int(row['Anomaly_Count'])}")

    print("\nWhat changed:")

    for metric in metrics:

        if row[f"{metric}_Anomaly"]:

            change = row[f"{metric}_Change_%"]

            direction = "increased" if change > 0 else "decreased"

            print(
                f"- {metric.replace('_', ' ')} "
                f"{direction} by {abs(change):.2f}%"
            )

    print("\nBusiness interpretation:")

    if row["Revenue_Change_%"] < -20:
        print(
            "- Revenue dropped significantly compared with "
            "the recent 7-day baseline."
        )

    elif row["Revenue_Change_%"] > 20:
        print(
            "- Revenue increased significantly compared with "
            "the recent 7-day baseline."
        )

    if row["Orders_Change_%"] < -20:
        print(
            "- Order volume dropped significantly."
        )

    elif row["Orders_Change_%"] > 20:
        print(
            "- Order volume increased significantly."
        )

    if row["Cancellation_Rate_Change_%"] > 20:
        print(
            "- Cancellation rate increased significantly."
        )

    print("\nRecommended investigation:")

    print(
        "- Check product availability and inventory."
    )

    print(
        "- Review order processing and fulfilment performance."
    )

    print(
        "- Investigate unusual category or product-level changes."
    )