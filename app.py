import streamlit as st
import pandas as pd

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="AI Anomaly Agent",
    page_icon="🚨",
    layout="wide"
)

# --------------------------------
# TITLE
# --------------------------------

st.title("🤖 AI Anomaly Agent")
st.subheader("Amazon Sales Business Monitoring Dashboard")

st.write(
    "This dashboard monitors business metrics and "
    "identifies unusual changes using statistical "
    "and machine learning techniques."
)

# --------------------------------
# LOAD DATA
# --------------------------------

@st.cache_data
def load_data():

    df = pd.read_csv(
        "data/daily_business_metrics.csv"
    )

    df["Date"] = pd.to_datetime(df["Date"])

    df = df.sort_values("Date")

    return df


df = load_data()

# --------------------------------
# ANOMALY DETECTION
# --------------------------------

df["Revenue_Change"] = (
    df["Revenue"]
    .pct_change()
    .fillna(0) * 100
)

df["Orders_Change"] = (
    df["Orders"]
    .pct_change()
    .fillna(0) * 100
)

df["Quantity_Change"] = (
    df["Quantity"]
    .pct_change()
    .fillna(0) * 100
)

df["Anomaly_Count"] = (
    (df["Revenue_Change"].abs() > 20).astype(int)
    +
    (df["Orders_Change"].abs() > 20).astype(int)
    +
    (df["Quantity_Change"].abs() > 20).astype(int)
    +
    (df["Cancellation_Rate"].pct_change().abs() > 20).astype(int)
)

def get_severity(count):

    if count >= 3:
        return "🔴 Critical"

    elif count == 2:
        return "🟠 High"

    elif count == 1:
        return "🟡 Medium"

    else:
        return "🟢 Normal"


df["Severity"] = df["Anomaly_Count"].apply(get_severity)

anomalies = df[
    df["Anomaly_Count"] > 0
].copy()

# --------------------------------
# BASIC KPIs
# --------------------------------

total_revenue = df["Revenue"].sum()

total_orders = df["Orders"].sum()

total_quantity = df["Quantity"].sum()

average_cancellation = (
    df["Cancellation_Rate"].mean()
)

average_aov = df["AOV"].mean()

# --------------------------------
# KPI CARDS
# --------------------------------

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "💰 Total Revenue",
        f"₹{total_revenue:,.2f}"
    )

with col2:
    st.metric(
        "📦 Total Orders",
        f"{total_orders:,.0f}"
    )

with col3:
    st.metric(
        "🛒 Total Quantity",
        f"{total_quantity:,.0f}"
    )

with col4:
    st.metric(
        "❌ Avg Cancellation Rate",
        f"{average_cancellation:.2f}%"
    )

with col5:
    st.metric(
        "💵 Average AOV",
        f"₹{average_aov:,.2f}"
    )

# --------------------------------
# ANOMALY SUMMARY
# --------------------------------

st.header("🚨 Anomaly Detection")

critical_count = len(
    anomalies[
        anomalies["Severity"] == "🔴 Critical"
    ]
)

high_count = len(
    anomalies[
        anomalies["Severity"] == "🟠 High"
    ]
)

medium_count = len(
    anomalies[
        anomalies["Severity"] == "🟡 Medium"
    ]
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🔴 Critical",
        critical_count
    )

with col2:
    st.metric(
        "🟠 High",
        high_count
    )

with col3:
    st.metric(
        "🟡 Medium",
        medium_count
    )
# --------------------------------
# ANOMALY TABLE & FILTERS
# --------------------------------

st.header("🚨 Detected Business Anomalies")

# Severity Filter
severity_options = [
    "All",
    "🔴 Critical",
    "🟠 High",
    "🟡 Medium"
]

selected_severity = st.selectbox(
    "Select Severity",
    severity_options
)

# Date Filter
min_date = anomalies["Date"].min().date()
max_date = anomalies["Date"].max().date()

selected_dates = st.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# --------------------------------
# APPLY FILTERS
# --------------------------------

filtered_anomalies = anomalies.copy()

# Apply severity filter
if selected_severity != "All":

    filtered_anomalies = filtered_anomalies[
        filtered_anomalies["Severity"] == selected_severity
    ]

# Apply date filter
if isinstance(selected_dates, tuple) and len(selected_dates) == 2:

    start_date = pd.Timestamp(selected_dates[0])
    end_date = pd.Timestamp(selected_dates[1])

    filtered_anomalies = filtered_anomalies[
        (filtered_anomalies["Date"] >= start_date)
        &
        (filtered_anomalies["Date"] <= end_date)
    ]

# --------------------------------
# SHOW FILTERED ANOMALIES
# --------------------------------

if len(filtered_anomalies) > 0:

    anomaly_display = filtered_anomalies[
        [
            "Date",
            "Revenue",
            "Orders",
            "Quantity",
            "Cancellation_Rate",
            "Anomaly_Count",
            "Severity"
        ]
    ].copy()

    st.dataframe(
        anomaly_display,
        width="stretch"
    )

else:

    st.info(
        "No anomalies found for the selected filters."
    )

# --------------------------------
# REVENUE TREND
# --------------------------------

st.header("📈 Revenue Trend")

st.line_chart(
    df.set_index("Date")["Revenue"]
)

# --------------------------------
# ORDERS TREND
# --------------------------------
st.header("📈 Revenue Trend")

st.line_chart(
    df.set_index("Date")["Revenue"]
)
# --------------------------------
# CANCELLATION RATE
# --------------------------------

st.header("❌ Cancellation Rate")

st.line_chart(
    df.set_index("Date")["Cancellation_Rate"]
)

# --------------------------------
# AOV TREND
# --------------------------------

st.header("💵 Average Order Value")

st.line_chart(
    df.set_index("Date")["AOV"]
)

# --------------------------------
# DATA TABLE
# --------------------------------

st.header("📋 Daily Business Metrics")

st.dataframe(
    df,
    width="stretch"
)