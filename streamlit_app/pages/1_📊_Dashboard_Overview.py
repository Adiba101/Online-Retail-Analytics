import streamlit as st
import pandas as pd
import plotly.express as px
from utils import ONLINE_RETAIL

# -------------------------------------------------------
# PAGE TITLE
# -------------------------------------------------------

st.title("📊 Dashboard Overview")
st.caption("Complete overview of your online retail business performance.")

# -------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------

@st.cache_data
def load_data():
    if not ONLINE_RETAIL.exists():
        st.error(f"Dataset not found:\n{ONLINE_RETAIL}")
        return pd.DataFrame()

    df = pd.read_csv(ONLINE_RETAIL)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    return df


df = load_data()

if df.empty:
    st.stop()

# -------------------------------------------------------
# KPI VALUES
# -------------------------------------------------------

revenue = df["Revenue"].sum()
orders = df["Invoice"].nunique()
customers = df["Customer ID"].nunique()
products = df["StockCode"].nunique()
cancelled = int(df["Cancelled"].sum())
guest_orders = int(df["GuestCheckout"].sum())

# -------------------------------------------------------
# KPI CARDS
# -------------------------------------------------------

row1 = st.columns(3)

row1[0].metric(
    "💰 Total Revenue",
    f"${revenue:,.0f}"
)

row1[1].metric(
    "🛒 Orders",
    f"{orders:,}"
)

row1[2].metric(
    "👥 Customers",
    f"{customers:,}"
)

row2 = st.columns(3)

row2[0].metric(
    "📦 Products",
    f"{products:,}"
)

row2[1].metric(
    "❌ Cancelled Orders",
    f"{cancelled:,}"
)

row2[2].metric(
    "🛍 Guest Orders",
    f"{guest_orders:,}"
)

st.divider()

# -------------------------------------------------------
# MONTHLY REVENUE
# -------------------------------------------------------

monthly = (
    df.groupby(df["InvoiceDate"].dt.to_period("M"))["Revenue"]
    .sum()
    .reset_index()
)

monthly["InvoiceDate"] = monthly["InvoiceDate"].astype(str)

fig = px.line(
    monthly,
    x="InvoiceDate",
    y="Revenue",
    markers=True,
    title="📈 Monthly Revenue Trend",
    template="plotly_dark",
    color_discrete_sequence=["#00E5FF"]
)

fig.update_layout(
    height=450,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# TWO CHARTS
# -------------------------------------------------------

left, right = st.columns(2)

with left:

    country = (
        df.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        country,
        x="Country",
        y="Revenue",
        title="🌍 Top Countries by Revenue",
        color="Revenue",
        template="plotly_dark",
        color_continuous_scale="Viridis"
    )

    fig.update_layout(
        height=420,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:

    top_products = (
        df.groupby("Description")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        top_products,
        x="Revenue",
        y="Description",
        orientation="h",
        title="🏆 Top 10 Products",
        color="Revenue",
        template="plotly_dark",
        color_continuous_scale="Turbo"
    )

    fig.update_layout(
        height=420,
        yaxis=dict(categoryorder="total ascending"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# COUNTRY PIE CHART
# -------------------------------------------------------

top5 = (
    df.groupby("Country")["Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(5)
    .reset_index()
)

fig = px.pie(
    top5,
    names="Country",
    values="Revenue",
    hole=0.5,
    title="🌎 Revenue Share by Top 5 Countries",
    template="plotly_dark"
)

fig.update_layout(
    height=450,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# BUSINESS INSIGHTS
# -------------------------------------------------------

st.markdown("## 💡 Business Insights")

c1, c2 = st.columns(2)

with c1:
    st.success(
        """
✅ Revenue trend helps identify seasonal sales.

✅ Customer growth reflects market expansion.

✅ Top-selling products generate most revenue.
"""
    )

with c2:
    st.info(
        """
📈 Track monthly performance.

🌍 Compare country-wise sales.

📦 Monitor product demand.
"""
    )

st.divider()

st.caption("NeuralRetail AI • Dashboard Overview")