import pandas as pd
from sklearn.ensemble import IsolationForest

# Load daily business metrics
df = pd.read_csv("data/daily_business_metrics.csv")

# Convert Date
df["Date"] = pd.to_datetime(df["Date"])

# Sort by date
df = df.sort_values("Date").reset_index(drop=True)


# --------------------------------
# 1. STATISTICAL ANOMALY DETECTION
# --------------------------------

metrics = [
    "Revenue",
    "Orders",
    "Quantity",
    "Cancellation_Rate",
    "AOV"
]

for metric in metrics:

    # 7-day moving average
    df[f"{metric}_7Day_Avg"] = (
        df[metric].rolling(window=7).mean()
    )

    # Percentage change
    df[f"{metric}_Change_%"] = (
        (df[metric] - df[f"{metric}_7Day_Avg"])
        / df[f"{metric}_7Day_Avg"]
    ) * 100

    # Anomaly if change > 20%
    df[f"{metric}_Anomaly"] = (
        df[f"{metric}_Change_%"].abs() > 20
    )


# Count statistical anomalies
anomaly_columns = [
    f"{metric}_Anomaly"
    for metric in metrics
]

df["Statistical_Anomaly_Count"] = (
    df[anomaly_columns].sum(axis=1)
)


# --------------------------------
# 2. MACHINE LEARNING DETECTION
# --------------------------------

features = [
    "Revenue",
    "Orders",
    "Quantity",
    "Cancellation_Rate",
    "AOV"
]

X = df[features]

model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

df["ML_Anomaly"] = model.fit_predict(X)


# Convert ML result to easy format

df["ML_Anomaly_Flag"] = (
    df["ML_Anomaly"] == -1
)


# --------------------------------
# 3. FINAL ANOMALY SCORE
# --------------------------------

df["Final_Anomaly_Score"] = (
    df["Statistical_Anomaly_Count"]
    + df["ML_Anomaly_Flag"].astype(int)
)


# --------------------------------
# 4. FINAL SEVERITY
# --------------------------------

def get_final_severity(score):

    if score == 0:
        return "Normal"

    elif score == 1:
        return "Medium"

    elif score <= 3:
        return "High"

    else:
        return "Critical"


df["Final_Severity"] = (
    df["Final_Anomaly_Score"]
    .apply(get_final_severity)
)


# --------------------------------
# 5. DISPLAY FINAL ANOMALIES
# --------------------------------

print("\nFINAL ANOMALY REPORT")

result = df[
    df["Final_Anomaly_Score"] > 0
][
    [
        "Date",
        "Revenue",
        "Orders",
        "Quantity",
        "Cancellation_Rate",
        "AOV",
        "Statistical_Anomaly_Count",
        "ML_Anomaly_Flag",
        "Final_Anomaly_Score",
        "Final_Severity"
    ]
]

print(result)