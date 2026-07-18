import streamlit as st
import pandas as pd
import plotly.express as px
from utils import ONLINE_RETAIL

# ----------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------

st.title("📂 Dataset Overview")
st.caption("Explore and understand the online retail dataset.")

# ----------------------------------------------------
# LOAD DATA
# ----------------------------------------------------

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

# ----------------------------------------------------
# DATASET INFORMATION
# ----------------------------------------------------

rows = df.shape[0]
cols = df.shape[1]

missing = df.isna().sum().sum()

duplicates = df.duplicated().sum()

memory = round(
    df.memory_usage(deep=True).sum() / 1024 / 1024,
    2
)

# ----------------------------------------------------
# KPI CARDS
# ----------------------------------------------------

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "📄 Rows",
    f"{rows:,}"
)

c2.metric(
    "📊 Columns",
    cols
)

c3.metric(
    "❌ Missing",
    f"{missing:,}"
)

c4.metric(
    "📑 Duplicates",
    f"{duplicates:,}"
)

c5.metric(
    "💾 Memory",
    f"{memory} MB"
)

st.divider()

# ----------------------------------------------------
# DATASET PREVIEW
# ----------------------------------------------------

st.subheader("👀 Dataset Preview")

preview = st.radio(
    "Choose View",
    [
        "First 10 Rows",
        "Last 10 Rows",
        "Random Sample"
    ],
    horizontal=True
)

if preview == "First 10 Rows":
    st.dataframe(
        df.head(10),
        use_container_width=True
    )

elif preview == "Last 10 Rows":
    st.dataframe(
        df.tail(10),
        use_container_width=True
    )

else:
    st.dataframe(
        df.sample(10, random_state=42),
        use_container_width=True
    )

st.divider()

# ----------------------------------------------------
# DATA TYPES
# ----------------------------------------------------

st.subheader("📊 Dataset Structure")

left, right = st.columns(2)

with left:

    dtype = (
        df.dtypes
        .astype(str)
        .value_counts()
        .reset_index()
    )

    dtype.columns = [
        "Data Type",
        "Count"
    ]

    fig = px.pie(
        dtype,
        names="Data Type",
        values="Count",
        hole=0.55,
        template="plotly_dark",
        title="Column Data Types"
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

with right:

    info = pd.DataFrame({
        "Column": df.columns,
        "Type": df.dtypes.astype(str),
        "Missing": df.isna().sum()
    })

    st.dataframe(
        info,
        use_container_width=True,
        height=420
    )

st.divider()

# ----------------------------------------------------
# SUMMARY STATISTICS
# ----------------------------------------------------

st.subheader("📈 Numerical Summary")

st.dataframe(
    df.describe().T,
    use_container_width=True
)

st.divider()

# ----------------------------------------------------
# MISSING VALUES
# ----------------------------------------------------

st.subheader("❌ Missing Values Analysis")

missing_df = (
    df.isnull()
    .sum()
    .reset_index()
)

missing_df.columns = [
    "Column",
    "Missing Values"
]

missing_df = missing_df[
    missing_df["Missing Values"] > 0
]

if len(missing_df) > 0:

    fig = px.bar(
        missing_df,
        x="Column",
        y="Missing Values",
        color="Missing Values",
        template="plotly_dark",
        color_continuous_scale="Reds",
        title="Missing Values by Column"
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

else:

    st.success("🎉 No Missing Values Found!")

st.divider()

# ----------------------------------------------------
# COUNTRY DISTRIBUTION
# ----------------------------------------------------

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
        color="Revenue",
        template="plotly_dark",
        color_continuous_scale="Viridis",
        title="Top Countries by Revenue"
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
        color_continuous_scale="Turbo",
        template="plotly_dark",
        title="Top 10 Products"
    )

    fig.update_layout(
        height=450,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(categoryorder="total ascending")
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# ----------------------------------------------------
# REVENUE DISTRIBUTION
# ----------------------------------------------------

left, right = st.columns(2)

with left:

    fig = px.histogram(
        df,
        x="Revenue",
        nbins=50,
        template="plotly_dark",
        color_discrete_sequence=["#00E5FF"],
        title="Revenue Distribution"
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

with right:

    fig = px.histogram(
        df,
        x="Quantity",
        nbins=50,
        template="plotly_dark",
        color_discrete_sequence=["#7C4DFF"],
        title="Quantity Distribution"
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

# ----------------------------------------------------
# MONTHLY ORDERS
# ----------------------------------------------------

monthly = (
    df.groupby(df["InvoiceDate"].dt.to_period("M"))
    ["Invoice"]
    .nunique()
    .reset_index()
)

monthly["InvoiceDate"] = monthly["InvoiceDate"].astype(str)

fig = px.line(
    monthly,
    x="InvoiceDate",
    y="Invoice",
    markers=True,
    template="plotly_dark",
    color_discrete_sequence=["#00E676"],
    title="Monthly Orders"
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

st.divider()

# ----------------------------------------------------
# DATASET QUALITY
# ----------------------------------------------------

st.subheader("📋 Dataset Quality")

q1, q2, q3 = st.columns(3)

q1.metric(
    "Countries",
    df["Country"].nunique()
)

q2.metric(
    "Products",
    df["StockCode"].nunique()
)

q3.metric(
    "Date Range",
    f"{df['InvoiceDate'].dt.year.min()} - {df['InvoiceDate'].dt.year.max()}"
)

st.divider()

# ----------------------------------------------------
# BUSINESS INSIGHTS
# ----------------------------------------------------

st.markdown("## 💡 Dataset Insights")

col1, col2 = st.columns(2)

with col1:

    st.success("""
✅ Cleaned retail dataset

✅ Transaction-level records

✅ Revenue already calculated

✅ Suitable for forecasting

✅ Customer segmentation ready
""")

with col2:

    st.info("""
📈 Supports sales analytics

📦 Inventory optimization

👥 Customer behavior analysis

🤖 Machine learning models

📊 Business intelligence dashboards
""")

st.divider()

st.caption("© NeuralRetail AI | Dataset Overview")
