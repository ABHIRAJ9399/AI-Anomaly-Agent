import pandas as pd
from sklearn.ensemble import IsolationForest

# Load daily business metrics
df = pd.read_csv("data/daily_business_metrics.csv")

# Select business metrics for ML
features = [
    "Revenue",
    "Orders",
    "Quantity",
    "Cancellation_Rate",
    "AOV"
]

X = df[features]

# Create Isolation Forest model
model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

# Train model and predict anomalies
df["ML_Anomaly"] = model.fit_predict(X)

# Display ML anomalies
print("\nMachine Learning Anomalies:")

print(
    df[df["ML_Anomaly"] == -1][
        [
            "Date",
            "Revenue",
            "Orders",
            "Quantity",
            "Cancellation_Rate",
            "AOV",
            "ML_Anomaly"
        ]
    ]
)