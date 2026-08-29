import pandas as pd

# Load daily business metrics
df = pd.read_csv("data/daily_business_metrics.csv")

# Convert Date
df["Date"] = pd.to_datetime(df["Date"])

# Sort data
df = df.sort_values("Date").reset_index(drop=True)

# Metrics we want to monitor
metrics = [
    "Revenue",
    "Orders",
    "Quantity",
    "Cancellation_Rate",
    "AOV"
]

# --------------------------------
# CALCULATE 7-DAY BASELINE
# --------------------------------

for metric in metrics:

    df[f"{metric}_7Day_Avg"] = (
        df[metric].rolling(window=7).mean()
    )

    df[f"{metric}_Change_%"] = (
        (df[metric] - df[f"{metric}_7Day_Avg"])
        / df[f"{metric}_7Day_Avg"]
    ) * 100


# --------------------------------
# DETECT ANOMALIES
# --------------------------------

for metric in metrics:

    df[f"{metric}_Anomaly"] = (
        df[f"{metric}_Change_%"].abs() > 20
    )


anomaly_columns = [
    f"{metric}_Anomaly"
    for metric in metrics
]

df["Anomaly_Count"] = (
    df[anomaly_columns].sum(axis=1)
)


# --------------------------------
# SELECT BUSINESS ANOMALIES
# --------------------------------

business_anomalies = df[
    df["Anomaly_Count"] >= 2
].copy()


# --------------------------------
# CREATE STRUCTURED AI INPUT
# --------------------------------

reports = []

for _, row in business_anomalies.iterrows():

    changes = {}

    for metric in metrics:

        if row[f"{metric}_Anomaly"]:

            changes[metric] = round(
                row[f"{metric}_Change_%"], 2
            )

    report = {
        "Date": row["Date"].strftime("%Y-%m-%d"),
        "Anomaly_Count": int(row["Anomaly_Count"]),
        "Revenue": round(row["Revenue"], 2),
        "Orders": int(row["Orders"]),
        "Quantity": int(row["Quantity"]),
        "Cancellation_Rate": round(
            row["Cancellation_Rate"], 2
        ),
        "AOV": round(row["AOV"], 2),
        "Changes": changes
    }

    reports.append(report)


# --------------------------------
# DISPLAY STRUCTURED REPORT
# --------------------------------

print("\nSTRUCTURED AI INPUT")

for report in reports:

    print("\n" + "=" * 60)

    print(f"Date: {report['Date']}")

    print(
        f"Anomaly Count: "
        f"{report['Anomaly_Count']}"
    )

    print(f"Revenue: ₹{report['Revenue']}")

    print(f"Orders: {report['Orders']}")

    print(f"Quantity: {report['Quantity']}")

    print(
        f"Cancellation Rate: "
        f"{report['Cancellation_Rate']}%"
    )

    print(f"AOV: ₹{report['AOV']}")

    print("Metric Changes:")

    for metric, change in report["Changes"].items():

        direction = (
            "increased"
            if change > 0
            else "decreased"
        )

        print(
            f"- {metric}: "
            f"{direction} by "
            f"{abs(change)}%"
        )