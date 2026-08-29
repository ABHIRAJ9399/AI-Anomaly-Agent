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
# REVENUE TREND
# --------------------------------

st.header("📈 Revenue Trend")

st.line_chart(
    df.set_index("Date")["Revenue"]
)

# --------------------------------
# ORDERS TREND
# --------------------------------

st.header("📦 Orders Trend")

st.line_chart(
    df.set_index("Date")["Orders"]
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
    use_container_width=True
)