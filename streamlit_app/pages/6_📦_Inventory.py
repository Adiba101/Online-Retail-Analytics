import streamlit as st
import pandas as pd
import plotly.express as px
from utils import ONLINE_RETAIL

# --------------------------------------------------------
# PAGE TITLE
# --------------------------------------------------------

st.title("📦 Inventory Dashboard")
st.caption(
    "Monitor inventory movement, product performance and stock trends."
)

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
# CREATE INVENTORY VALUE
# --------------------------------------------------------

df["Inventory Value"] = (
    df["Quantity"] *
    df["Price"]
)

# --------------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------------

st.sidebar.header("🎯 Inventory Filters")

countries = sorted(
    df["Country"].dropna().unique()
)

selected_country = st.sidebar.selectbox(

    "Country",

    ["All Countries"] + countries

)

if selected_country != "All Countries":

    df = df[
        df["Country"] ==
        selected_country
    ]


years = sorted(
    df["InvoiceDate"]
    .dt.year
    .dropna()
    .unique()
)

selected_year = st.sidebar.selectbox(

    "Year",

    ["All Years"] + list(years)

)

if selected_year != "All Years":

    df = df[
        df["InvoiceDate"].dt.year ==
        selected_year
    ]

# --------------------------------------------------------
# KPI VALUES
# --------------------------------------------------------

total_products = df["StockCode"].nunique()

total_quantity = df["Quantity"].sum()

inventory_value = df["Inventory Value"].sum()

avg_quantity = df.groupby(
    "StockCode"
)["Quantity"].sum().mean()

countries_count = df["Country"].nunique()

top_product = (

    df.groupby("Description")["Quantity"]

    .sum()

    .sort_values(ascending=False)

    .index[0]

)

# --------------------------------------------------------
# KPI CARDS
# --------------------------------------------------------

row1 = st.columns(3)

row1[0].metric(
    "📦 Products",
    f"{total_products:,}"
)

row1[1].metric(
    "🛒 Quantity Sold",
    f"{total_quantity:,.0f}"
)

row1[2].metric(
    "💰 Inventory Value",
    f"${inventory_value:,.0f}"
)

row2 = st.columns(3)

row2[0].metric(
    "📈 Avg Qty / Product",
    f"{avg_quantity:.1f}"
)

row2[1].metric(
    "🌍 Countries",
    f"{countries_count}"
)

row2[2].metric(
    "🏆 Top Product",
    top_product[:20]
)

st.divider()

# --------------------------------------------------------
# MONTHLY INVENTORY MOVEMENT
# --------------------------------------------------------

monthly = (

    df.groupby(
        df["InvoiceDate"].dt.to_period("M")
    )["Quantity"]

    .sum()

    .reset_index()

)

monthly["InvoiceDate"] = (
    monthly["InvoiceDate"]
    .astype(str)
)

fig = px.line(

    monthly,

    x="InvoiceDate",

    y="Quantity",

    markers=True,

    template="plotly_dark",

    color_discrete_sequence=["#00E5FF"],

    title="📈 Monthly Inventory Movement"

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
# DAILY INVENTORY MOVEMENT
# --------------------------------------------------------

daily = (

    df.groupby(
        df["InvoiceDate"].dt.date
    )["Quantity"]

    .sum()

    .reset_index()

)

fig = px.area(

    daily,

    x="InvoiceDate",

    y="Quantity",

    template="plotly_dark",

    color_discrete_sequence=["#4CAF50"],

    title="📅 Daily Inventory Movement"

)

fig.update_layout(

    height=430,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# --------------------------------------------------------
# INVENTORY VALUE TREND
# --------------------------------------------------------

inventory_trend = (

    df.groupby(
        df["InvoiceDate"].dt.to_period("M")
    )["Inventory Value"]

    .sum()

    .reset_index()

)

inventory_trend["InvoiceDate"] = (
    inventory_trend["InvoiceDate"]
    .astype(str)
)

fig = px.bar(

    inventory_trend,

    x="InvoiceDate",

    y="Inventory Value",

    color="Inventory Value",

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="💰 Monthly Inventory Value"

)

fig.update_layout(

    height=430,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()
# --------------------------------------------------------
# TOP PRODUCTS
# --------------------------------------------------------

st.subheader("🏆 Product Performance")

left, right = st.columns(2)

with left:

    top_qty = (

        df.groupby("Description")["Quantity"]

        .sum()

        .sort_values(ascending=False)

        .head(15)

        .reset_index()

    )

    fig = px.bar(

        top_qty,

        x="Quantity",

        y="Description",

        orientation="h",

        color="Quantity",

        template="plotly_dark",

        color_continuous_scale="Turbo",

        title="📦 Top 15 Products by Quantity"

    )

    fig.update_layout(

        height=520,

        yaxis=dict(categoryorder="total ascending"),

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )



with right:

    top_value = (

        df.groupby("Description")["Inventory Value"]

        .sum()

        .sort_values(ascending=False)

        .head(15)

        .reset_index()

    )

    fig = px.bar(

        top_value,

        x="Inventory Value",

        y="Description",

        orientation="h",

        color="Inventory Value",

        template="plotly_dark",

        color_continuous_scale="Viridis",

        title="💰 Highest Inventory Value Products"

    )

    fig.update_layout(

        height=520,

        yaxis=dict(categoryorder="total ascending"),

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()



# --------------------------------------------------------
# COUNTRY ANALYSIS
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    country_qty = (

        df.groupby("Country")["Quantity"]

        .sum()

        .sort_values(ascending=False)

        .head(10)

        .reset_index()

    )

    fig = px.bar(

        country_qty,

        x="Country",

        y="Quantity",

        color="Quantity",

        template="plotly_dark",

        color_continuous_scale="Blues",

        title="🌍 Quantity Sold by Country"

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

    country_value = (

        df.groupby("Country")["Inventory Value"]

        .sum()

        .sort_values(ascending=False)

        .head(10)

        .reset_index()

    )

    fig = px.bar(

        country_value,

        x="Country",

        y="Inventory Value",

        color="Inventory Value",

        template="plotly_dark",

        color_continuous_scale="Plasma",

        title="💰 Inventory Value by Country"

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



# --------------------------------------------------------
# ABC ANALYSIS
# --------------------------------------------------------

st.subheader("⭐ ABC Product Analysis")

abc = (

    df.groupby("Description")["Revenue"]

    .sum()

    .sort_values(ascending=False)

    .reset_index()

)

abc["Revenue %"] = (

    abc["Revenue"]

    /

    abc["Revenue"].sum()

)

abc["Cumulative %"] = (

    abc["Revenue %"]

    .cumsum()

)

def abc_category(x):

    if x <= 0.80:

        return "A"

    elif x <= 0.95:

        return "B"

    else:

        return "C"

abc["Category"] = abc["Cumulative %"].apply(
    abc_category
)

left, right = st.columns(2)

with left:

    category_count = (

        abc["Category"]

        .value_counts()

        .reset_index()

    )

    category_count.columns = [

        "Category",

        "Products"

    ]

    fig = px.pie(

        category_count,

        names="Category",

        values="Products",

        hole=0.6,

        template="plotly_dark",

        title="📦 ABC Classification"

    )

    fig.update_layout(

        height=430,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )



with right:

    abc_value = (

        abc.groupby("Category")["Revenue"]

        .sum()

        .reset_index()

    )

    fig = px.bar(

        abc_value,

        x="Category",

        y="Revenue",

        color="Revenue",

        template="plotly_dark",

        color_continuous_scale="Turbo",

        title="💰 Revenue Contribution"

    )

    fig.update_layout(

        height=430,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()



# --------------------------------------------------------
# PRODUCT CONTRIBUTION (PARETO)
# --------------------------------------------------------

st.subheader("📈 Product Revenue Contribution")

pareto = abc.head(20)

fig = px.bar(

    pareto,

    x="Description",

    y="Revenue",

    color="Revenue",

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="Top Revenue Generating Products"

)

fig.update_layout(

    height=500,

    xaxis_tickangle=-60,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()
# --------------------------------------------------------
# PRODUCT MOVEMENT ANALYSIS
# --------------------------------------------------------

st.subheader("🚀 Product Movement Analysis")

movement = (

    df.groupby("Description")
    .agg(

        Quantity=("Quantity", "sum"),

        Revenue=("Revenue", "sum"),

        Orders=("Invoice", "nunique")

    )

    .reset_index()

)


q75 = movement["Quantity"].quantile(0.75)
q25 = movement["Quantity"].quantile(0.25)


def movement_label(q):

    if q >= q75:
        return "🔥 Fast Moving"

    elif q <= q25:
        return "🐢 Slow Moving"

    else:
        return "📦 Normal"


movement["Category"] = (
    movement["Quantity"]
    .apply(movement_label)
)


left, right = st.columns(2)

with left:

    category = (

        movement["Category"]

        .value_counts()

        .reset_index()

    )

    category.columns = [

        "Category",

        "Products"

    ]


    fig = px.pie(

        category,

        names="Category",

        values="Products",

        hole=0.6,

        template="plotly_dark",

        title="📦 Product Movement"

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

    fig = px.scatter(

        movement,

        x="Quantity",

        y="Revenue",

        size="Orders",

        color="Category",

        hover_data=["Description"],

        template="plotly_dark",

        title="💎 Product Performance"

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
# QUANTITY DISTRIBUTION
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    fig = px.histogram(

        df,

        x="Quantity",

        nbins=50,

        template="plotly_dark",

        color_discrete_sequence=["#00E5FF"],

        title="📊 Quantity Distribution"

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

    fig = px.box(

        df,

        y="Quantity",

        template="plotly_dark",

        color_discrete_sequence=["#FF9800"],

        title="📦 Quantity Spread"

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
# INVENTORY SUMMARY TABLE
# --------------------------------------------------------

st.subheader("📋 Inventory Summary")

summary = (

    movement

    .sort_values(

        "Revenue",

        ascending=False

    )

)

st.dataframe(

    summary,

    use_container_width=True,

    height=400

)



st.divider()

# --------------------------------------------------------
# INVENTORY HEALTH SCORE
# --------------------------------------------------------

st.subheader("📈 Inventory Health")


fast_products = len(

    movement[
        movement["Category"] ==
        "🔥 Fast Moving"
    ]

)

health_score = (

    fast_products
    /
    len(movement)
    *
    100

)

col1, col2 = st.columns(2)

with col1:

    st.metric(

        "📦 Inventory Health Score",

        f"{health_score:.1f}%"

    )


    st.metric(

        "🔥 Fast Moving Products",

        fast_products

    )


with col2:

    fig = px.pie(

        values=[

            health_score,

            100-health_score

        ],

        names=[

            "Healthy",

            "Needs Improvement"

        ],

        hole=0.7,

        template="plotly_dark",

        title="Inventory Health"

    )

    fig.update_layout(

        height=350,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )



st.divider()

# --------------------------------------------------------
# LOW PERFORMING PRODUCTS
# --------------------------------------------------------

st.subheader("⚠️ Lowest Performing Products")

low_products = (

    movement

    .sort_values(

        "Quantity"

    )

    .head(15)

)

st.dataframe(

    low_products,

    use_container_width=True

)



st.divider()

# --------------------------------------------------------
# AI BUSINESS INSIGHTS
# --------------------------------------------------------

st.subheader("💡 AI Inventory Insights")


top_product = (

    movement

    .sort_values(

        "Quantity",

        ascending=False

    )

    .iloc[0]

)


low_product = (

    movement

    .sort_values(

        "Quantity"

    )

    .iloc[0]

)


col1, col2 = st.columns(2)

with col1:

    st.success(f"""

### 📊 Inventory Summary

✅ Products Analysed:
**{len(movement):,}**

📦 Total Quantity:
**{movement['Quantity'].sum():,.0f}**

💰 Total Inventory Value:
**${df['Inventory Value'].sum():,.0f}**

🔥 Best Selling Product:
**{top_product['Description']}**

""")



with col2:

    st.info(f"""

### 🎯 Smart Recommendations

🚀 Increase stock of:
**{top_product['Description']}**

🐢 Review or discount:
**{low_product['Description']}**

📦 Monitor slow-moving inventory

💰 Focus on Category A products

🌍 Increase inventory in top-performing countries

""")



st.divider()

st.caption("© NeuralRetail AI | Inventory Dashboard")
