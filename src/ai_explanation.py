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

# --------------------------------
# LOCAL BUSINESS EXPLANATION
# --------------------------------

def generate_business_explanation(row, metrics):

    changes = []

    # Check each anomalous metric
    for metric in metrics:

        if row[f"{metric}_Anomaly"]:

            change = row[f"{metric}_Change_%"]

            direction = (
                "increased"
                if change > 0
                else "decreased"
            )

            changes.append(
                f"{metric.replace('_', ' ')} "
                f"{direction} by {abs(change):.2f}%"
            )

    # --------------------------------
    # DETERMINE SEVERITY
    # --------------------------------

    anomaly_count = int(row["Anomaly_Count"])

    if anomaly_count >= 4:
        severity = "CRITICAL"
    elif anomaly_count >= 2:
        severity = "HIGH"
    else:
        severity = "MEDIUM"

    # --------------------------------
    # BUILD EXPLANATION
    # --------------------------------

    explanation = []

    explanation.append(
        f"{severity} BUSINESS ANOMALY detected "
        f"on {row['Date'].date()}."
    )

    explanation.append("")

    explanation.append("What changed:")

    for change in changes:
        explanation.append(f"- {change}")

    explanation.append("")

    explanation.append("Business interpretation:")

    # Revenue
    revenue_change = row["Revenue_Change_%"]

    if revenue_change < -20:

        explanation.append(
            "- Revenue declined significantly compared "
            "with the recent 7-day baseline."
        )

    elif revenue_change > 20:

        explanation.append(
            "- Revenue increased significantly compared "
            "with the recent 7-day baseline."
        )

    # Orders
    orders_change = row["Orders_Change_%"]

    if orders_change < -20:

        explanation.append(
            "- Order volume declined significantly, "
            "indicating lower business activity."
        )

    elif orders_change > 20:

        explanation.append(
            "- Order volume increased significantly."
        )

    # Quantity
    quantity_change = row["Quantity_Change_%"]

    if quantity_change < -20:

        explanation.append(
            "- Quantity sold declined significantly."
        )

    elif quantity_change > 20:

        explanation.append(
            "- Quantity sold increased significantly."
        )

    # Cancellation
    cancellation_change = row["Cancellation_Rate_Change_%"]

    if cancellation_change > 20:

        explanation.append(
            "- Cancellation rate increased significantly "
            "and should be investigated."
        )

    elif cancellation_change < -20:

        explanation.append(
            "- Cancellation rate decreased significantly. "
            "This is not necessarily negative."
        )

    # --------------------------------
    # POSSIBLE INVESTIGATIONS
    # --------------------------------

    explanation.append("")

    explanation.append("Possible areas to investigate:")

    if revenue_change < -20 or orders_change < -20:

        explanation.append(
            "- Check product availability and inventory."
        )

        explanation.append(
            "- Review product/category-level sales."
        )

        explanation.append(
            "- Check traffic and customer demand."
        )

    if quantity_change < -20:

        explanation.append(
            "- Investigate products with unusually low sales."
        )

    if cancellation_change > 20:

        explanation.append(
            "- Review cancellation reasons and fulfilment issues."
        )

    explanation.append("")

    explanation.append(
        "Note: These are possible explanations. "
        "They should be validated using additional business data."
    )

    return "\n".join(explanation)


# --------------------------------
# GENERATE LOCAL AI-STYLE REPORT
# --------------------------------

print("\n")
print("=" * 60)
print("LOCAL AI BUSINESS EXPLANATIONS")
print("=" * 60)

for _, row in business_anomalies.iterrows():

    explanation = generate_business_explanation(
        row,
        metrics
    )

    print("\n" + "=" * 60)

    print(explanation)