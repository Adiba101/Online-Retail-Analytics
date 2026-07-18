import streamlit as st
import pandas as pd
import plotly.express as px
from utils import ONLINE_RETAIL


# --------------------------------------------------------
# PAGE TITLE
# --------------------------------------------------------

st.title("👥 Customer Dashboard")
st.caption("Analyze customer behavior, spending patterns and customer value.")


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

st.sidebar.header("🎯 Customer Filters")


countries = sorted(
    df["Country"]
    .dropna()
    .unique()
)


selected_country = st.sidebar.selectbox(
    "Country",
    ["All Countries"] + countries
)


if selected_country != "All Countries":

    df = df[
        df["Country"] == selected_country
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
        df["InvoiceDate"].dt.year == selected_year
    ]



# --------------------------------------------------------
# CUSTOMER DATA PREPARATION
# --------------------------------------------------------

customer_df = (

    df.groupby("Customer ID")
    .agg(

        Revenue=("Revenue","sum"),

        Orders=("Invoice","nunique"),

        Quantity=("Quantity","sum"),

        Country=("Country","first"),

        Last_Purchase=("InvoiceDate","max")

    )

    .reset_index()

)



customer_df["Avg_Order_Value"] = (
    customer_df["Revenue"]
    /
    customer_df["Orders"]
)



# Repeat customers

customer_df["Customer_Type"] = (
    customer_df["Orders"]
    .apply(
        lambda x:
        "Repeat Customer"
        if x > 1
        else
        "One Time Customer"
    )
)



# --------------------------------------------------------
# KPI VALUES
# --------------------------------------------------------

total_customers = (
    customer_df["Customer ID"]
    .nunique()
)


repeat_customers = (
    customer_df[
        customer_df["Customer_Type"]
        ==
        "Repeat Customer"
    ]
    .shape[0]
)


total_revenue = (
    customer_df["Revenue"]
    .sum()
)


avg_customer_value = (
    total_revenue /
    total_customers
    if total_customers
    else 0
)


avg_orders = (
    customer_df["Orders"]
    .mean()
)


total_products = (
    df["StockCode"]
    .nunique()
)



# --------------------------------------------------------
# KPI CARDS
# --------------------------------------------------------

row1 = st.columns(3)


row1[0].metric(
    "👥 Total Customers",
    f"{total_customers:,}"
)


row1[1].metric(
    "🔁 Repeat Customers",
    f"{repeat_customers:,}"
)


row1[2].metric(
    "💰 Customer Revenue",
    f"${total_revenue:,.0f}"
)



row2 = st.columns(3)


row2[0].metric(
    "💵 Avg Customer Value",
    f"${avg_customer_value:,.2f}"
)


row2[1].metric(
    "🛒 Avg Orders/Customer",
    f"{avg_orders:.2f}"
)


row2[2].metric(
    "📦 Products Purchased",
    f"{total_products:,}"
)



st.divider()



# --------------------------------------------------------
# CUSTOMER TYPE DISTRIBUTION
# --------------------------------------------------------

left, right = st.columns(2)


with left:


    customer_type = (
        customer_df
        .groupby("Customer_Type")
        .size()
        .reset_index(
            name="Customers"
        )
    )


    fig = px.pie(

        customer_type,

        names="Customer_Type",

        values="Customers",

        hole=0.6,

        template="plotly_dark",

        title="🥧 Customer Type Distribution"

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


    country_customers = (

        customer_df
        .groupby("Country")
        .size()
        .sort_values(
            ascending=False
        )
        .head(10)
        .reset_index(
            name="Customers"
        )

    )


    fig = px.bar(

        country_customers,

        x="Country",

        y="Customers",

        color="Customers",

        template="plotly_dark",

        color_continuous_scale="Viridis",

        title="🌍 Customers by Country"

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
# TOP CUSTOMERS BY REVENUE
# --------------------------------------------------------

top_customers = (

    customer_df
    .sort_values(
        "Revenue",
        ascending=False
    )
    .head(10)

)



fig = px.bar(

    top_customers,

    x="Customer ID",

    y="Revenue",

    color="Revenue",

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="🏆 Top 10 Customers by Revenue"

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
# CUSTOMER SPENDING DISTRIBUTION
# --------------------------------------------------------

left, right = st.columns(2)


with left:


    fig = px.histogram(

        customer_df,

        x="Revenue",

        nbins=50,

        template="plotly_dark",

        color_discrete_sequence=["#00E5FF"],

        title="💰 Customer Spending Distribution"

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

        customer_df,

        y="Revenue",

        template="plotly_dark",

        color_discrete_sequence=["#FF9800"],

        title="📦 Customer Revenue Spread"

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
# RFM CUSTOMER SEGMENTATION
# --------------------------------------------------------

st.subheader("🎯 Customer Segmentation (RFM Analysis)")


snapshot_date = (
    df["InvoiceDate"]
    .max()
    +
    pd.Timedelta(days=1)
)



rfm = (

    df.groupby("Customer ID")

    .agg(

        Recency=(
            "InvoiceDate",
            lambda x:
            (snapshot_date - x.max()).days
        ),

        Frequency=(
            "Invoice",
            "nunique"
        ),

        Monetary=(
            "Revenue",
            "sum"
        )

    )

    .reset_index()

)



# RFM Scores

rfm["R_Score"] = pd.qcut(

    rfm["Recency"],

    5,

    labels=[5,4,3,2,1],

    duplicates="drop"

)



rfm["F_Score"] = pd.qcut(

    rfm["Frequency"].rank(method="first"),

    5,

    labels=[1,2,3,4,5]

)



rfm["M_Score"] = pd.qcut(

    rfm["Monetary"].rank(method="first"),

    5,

    labels=[1,2,3,4,5]

)



rfm["RFM_Score"] = (

    rfm["R_Score"].astype(int)

    +

    rfm["F_Score"].astype(int)

    +

    rfm["M_Score"].astype(int)

)



def segment(score):

    if score >= 13:
        return "🏆 VIP Customers"

    elif score >= 10:
        return "⭐ Loyal Customers"

    elif score >= 7:
        return "🙂 Potential Customers"

    else:
        return "⚠️ Need Attention"



rfm["Segment"] = (

    rfm["RFM_Score"]

    .apply(segment)

)



segment_data = (

    rfm

    .groupby("Segment")

    .size()

    .reset_index(

        name="Customers"

    )

)



fig = px.bar(

    segment_data,

    x="Segment",

    y="Customers",

    color="Customers",

    template="plotly_dark",

    color_continuous_scale="Plasma",

    title="👥 Customer Segments"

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
# PURCHASE FREQUENCY ANALYSIS
# --------------------------------------------------------

frequency = (

    customer_df

    .groupby("Orders")

    .size()

    .reset_index(

        name="Customers"

    )

)



fig = px.bar(

    frequency,

    x="Orders",

    y="Customers",

    color="Customers",

    template="plotly_dark",

    color_continuous_scale="Blues",

    title="🛒 Purchase Frequency per Customer"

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
# CUSTOMER REVENUE TABLE
# --------------------------------------------------------

st.subheader("📋 Customer Revenue Summary")


customer_summary = (

    customer_df

    .sort_values(

        "Revenue",

        ascending=False

    )

    [["Customer ID",
      "Country",
      "Orders",
      "Quantity",
      "Revenue",
      "Avg_Order_Value"]]

)



st.dataframe(

    customer_summary,

    use_container_width=True,

    height=350

)



st.divider()



# --------------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------------

st.subheader("💡 Customer Insights")


col1, col2 = st.columns(2)



with col1:


    vip_count = (

        rfm[
            rfm["Segment"]
            ==
            "🏆 VIP Customers"
        ]

        .shape[0]

    )


    st.success(f"""

✅ Total Customers: **{total_customers:,}**


✅ Repeat Customers: **{repeat_customers:,}**


✅ VIP Customers: **{vip_count:,}**


✅ Average Customer Value:

**${avg_customer_value:,.2f}**

""")



with col2:


    best_customer = (

        top_customers.iloc[0]["Customer ID"]

        if not top_customers.empty

        else "N/A"

    )


    best_segment = (

        segment_data

        .sort_values(

            "Customers",

            ascending=False

        )

        .iloc[0]["Segment"]

    )



    st.info(f"""

🏆 Highest Spending Customer:

**{best_customer}**


🎯 Largest Customer Segment:

**{best_segment}**


📦 Products Available:

**{total_products:,}**


📈 Dashboard updates automatically with filters.

""")



st.divider()



st.caption(

"© NeuralRetail AI | Customer Dashboard"

)