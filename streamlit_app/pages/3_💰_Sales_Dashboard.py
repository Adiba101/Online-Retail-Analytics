import streamlit as st
import pandas as pd
import plotly.express as px
from utils import ONLINE_RETAIL

# --------------------------------------------------------
# PAGE TITLE
# --------------------------------------------------------

st.title("💰 Sales Dashboard")
st.caption("Analyze revenue, orders, products and sales performance.")

# --------------------------------------------------------
# LOAD DATA
# --------------------------------------------------------

@st.cache_data
def load_data():

    if not ONLINE_RETAIL.exists():
        st.error(f"Dataset not found:\n{ONLINE_RETAIL}")
        return pd.DataFrame()

    df = pd.read_csv(ONLINE_RETAIL)

    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"],
        errors="coerce"
    )

    return df


df = load_data()

if df.empty:
    st.stop()

# --------------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------------

st.sidebar.header("🎯 Sales Filters")

countries = sorted(df["Country"].dropna().unique())

selected_country = st.sidebar.selectbox(
    "Country",
    ["All Countries"] + countries
)

if selected_country != "All Countries":
    df = df[df["Country"] == selected_country]

years = sorted(df["InvoiceDate"].dt.year.dropna().unique())

selected_year = st.sidebar.selectbox(
    "Year",
    ["All Years"] + list(years)
)

if selected_year != "All Years":
    df = df[df["InvoiceDate"].dt.year == selected_year]

# --------------------------------------------------------
# KPI VALUES
# --------------------------------------------------------

revenue = df["Revenue"].sum()

orders = df["Invoice"].nunique()

quantity = df["Quantity"].sum()

avg_order = revenue / orders if orders else 0

products = df["StockCode"].nunique()

customers = df["Customer ID"].nunique()

# --------------------------------------------------------
# KPI CARDS
# --------------------------------------------------------

row1 = st.columns(3)

row1[0].metric(
    "💰 Revenue",
    f"${revenue:,.0f}"
)

row1[1].metric(
    "🛒 Orders",
    f"{orders:,}"
)

row1[2].metric(
    "📦 Quantity Sold",
    f"{quantity:,}"
)

row2 = st.columns(3)

row2[0].metric(
    "💵 Avg Order Value",
    f"${avg_order:,.2f}"
)

row2[1].metric(
    "👥 Customers",
    f"{customers:,}"
)

row2[2].metric(
    "🧾 Products",
    f"{products:,}"
)

st.divider()

# --------------------------------------------------------
# MONTHLY SALES
# --------------------------------------------------------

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
    template="plotly_dark",
    title="📈 Monthly Revenue Trend",
    color_discrete_sequence=["#00E5FF"]
)

fig.update_layout(
    height=450,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# --------------------------------------------------------
# DAILY SALES
# --------------------------------------------------------

daily = (
    df.groupby(df["InvoiceDate"].dt.date)["Revenue"]
    .sum()
    .reset_index()
)

fig = px.area(
    daily,
    x="InvoiceDate",
    y="Revenue",
    template="plotly_dark",
    title="📅 Daily Revenue",
    color_discrete_sequence=["#4CAF50"]
)

fig.update_layout(
    height=420,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# --------------------------------------------------------
# TOP COUNTRIES & TOP PRODUCTS
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    country_sales = (
        df.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        country_sales,
        x="Country",
        y="Revenue",
        color="Revenue",
        template="plotly_dark",
        color_continuous_scale="Viridis",
        title="🌍 Top 10 Countries by Revenue"
    )

    fig.update_layout(
        height=450,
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
        color="Revenue",
        template="plotly_dark",
        color_continuous_scale="Turbo",
        title="🏆 Top Selling Products"
    )

    fig.update_layout(
        height=450,
        yaxis=dict(categoryorder="total ascending"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------------
# DONUT CHART & QUANTITY BY COUNTRY
# --------------------------------------------------------

left, right = st.columns(2)

with left:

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
        hole=0.6,
        template="plotly_dark",
        title="🥧 Revenue Share (Top 5 Countries)"
    )

    fig.update_layout(
        height=420,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:

    qty = (
        df.groupby("Country")["Quantity"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        qty,
        x="Country",
        y="Quantity",
        color="Quantity",
        template="plotly_dark",
        color_continuous_scale="Blues",
        title="📦 Quantity Sold by Country"
    )

    fig.update_layout(
        height=420,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------------
# REVENUE DISTRIBUTION
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    fig = px.histogram(
        df,
        x="Revenue",
        nbins=50,
        template="plotly_dark",
        color_discrete_sequence=["#00E5FF"],
        title="💰 Revenue Distribution"
    )

    fig.update_layout(
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:

    fig = px.box(
        df,
        y="Revenue",
        template="plotly_dark",
        color_discrete_sequence=["#FF9800"],
        title="📦 Revenue Spread"
    )

    fig.update_layout(
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------------
# MONTHLY ORDERS
# --------------------------------------------------------

monthly_orders = (
    df.groupby(df["InvoiceDate"].dt.to_period("M"))["Invoice"]
    .nunique()
    .reset_index()
)

monthly_orders["InvoiceDate"] = monthly_orders["InvoiceDate"].astype(str)

fig = px.line(
    monthly_orders,
    x="InvoiceDate",
    y="Invoice",
    markers=True,
    template="plotly_dark",
    title="📈 Monthly Orders",
    color_discrete_sequence=["#7C4DFF"]
)

fig.update_layout(
    height=430,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------------
# SALES SUMMARY TABLE
# --------------------------------------------------------

st.subheader("📋 Country Sales Summary")

summary = (
    df.groupby("Country")
    .agg(
        Revenue=("Revenue", "sum"),
        Orders=("Invoice", "nunique"),
        Quantity=("Quantity", "sum")
    )
    .sort_values("Revenue", ascending=False)
)

st.dataframe(
    summary,
    use_container_width=True,
    height=350
)

st.divider()

# --------------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------------

st.subheader("💡 Sales Insights")

col1, col2 = st.columns(2)

with col1:

    st.success(f"""
✅ Total Revenue: **${revenue:,.0f}**

✅ Total Orders: **{orders:,}**

✅ Average Order Value: **${avg_order:,.2f}**

✅ Customers Served: **{customers:,}**
""")

with col2:

    top_country = country_sales.iloc[0]["Country"] if not country_sales.empty else "N/A"
    top_product = top_products.iloc[0]["Description"] if not top_products.empty else "N/A"

    st.info(f"""
🌍 Highest Revenue Country: **{top_country}**

🏆 Best Selling Product: **{top_product}**

📦 Total Products: **{products:,}**

📈 Dashboard updates automatically with filters.
""")

st.divider()

st.caption("© NeuralRetail AI | Sales Dashboard")
