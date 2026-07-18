import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------

st.set_page_config(
    page_title="Business Recommendation",
    page_icon="💡",
    layout="wide"
)

st.title("💡 AI Business Recommendation Dashboard")
st.caption(
    "Unified business intelligence powered by Sales, Customers, Churn, Inventory and Forecast analytics."
)

# --------------------------------------------------------
# PATHS
# --------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

SALES_FILE = BASE_DIR / "data" / "processed" / "online_retail_feature.csv"

RFM_FILE = BASE_DIR / "data" / "processed" / "customer_rfm.csv"

INVENTORY_FILE = BASE_DIR / "data" / "processed" / "product_inventory.csv"

FORECAST_FILE = BASE_DIR / "data" / "processed" / "forecast_results.csv"

# --------------------------------------------------------
# LOAD DATA
# --------------------------------------------------------

@st.cache_data
def load_data():

    sales = pd.read_csv(
        SALES_FILE,
        parse_dates=["InvoiceDate"]
    )

    rfm = pd.read_csv(RFM_FILE)

    inventory = pd.read_csv(INVENTORY_FILE)

    forecast = pd.read_csv(FORECAST_FILE)

    forecast["Date"] = pd.to_datetime(
        forecast["Date"]
    )

    return sales, rfm, inventory, forecast


sales, rfm, inventory, forecast = load_data()

# --------------------------------------------------------
# SIDEBAR
# --------------------------------------------------------

st.sidebar.header("🎯 Dashboard Filters")

countries = sorted(
    sales["Country"].dropna().unique()
)

selected_country = st.sidebar.selectbox(

    "Country",

    ["All Countries"] + countries

)

if selected_country != "All Countries":

    sales = sales[
        sales["Country"] == selected_country
    ]

years = sorted(
    sales["InvoiceDate"].dt.year.unique()
)

selected_year = st.sidebar.selectbox(

    "Year",

    ["All Years"] + list(years)

)

if selected_year != "All Years":

    sales = sales[
        sales["InvoiceDate"].dt.year == selected_year
    ]

# --------------------------------------------------------
# KPIs
# --------------------------------------------------------

revenue = sales["Revenue"].sum()

orders = sales["Invoice"].nunique()

customers = sales["Customer ID"].nunique()

products = sales["StockCode"].nunique()

avg_order = revenue / orders if orders else 0

high_risk = (
    rfm["Churned"].sum()
    if "Churned" in rfm.columns
    else 0
)

reorder = (
    inventory["ReorderFlag"].sum()
    if "ReorderFlag" in inventory.columns
    else 0
)

forecast_growth = (

    (
        (
            forecast[
                ["Prophet", "ARIMA", "SARIMA"]
            ].mean(axis=1).iloc[-1]
        )
        -
        forecast["Actual"].iloc[-1]
    )

    /

    forecast["Actual"].iloc[-1]

) * 100

# --------------------------------------------------------
# KPI CARDS
# --------------------------------------------------------

row1 = st.columns(4)

row1[0].metric(

    "💰 Revenue",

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

row1[3].metric(

    "📦 Products",

    f"{products:,}"

)

row2 = st.columns(4)

row2[0].metric(

    "💵 Avg Order",

    f"${avg_order:,.2f}"

)

row2[1].metric(

    "⚠ High Risk Customers",

    f"{high_risk:,}"

)

row2[2].metric(

    "📦 Reorder Items",

    f"{reorder:,}"

)

row2[3].metric(

    "📈 Forecast Growth",

    f"{forecast_growth:.2f}%"

)

st.divider()
# --------------------------------------------------------
# BUSINESS HEALTH SCORE
# --------------------------------------------------------

st.subheader("🏢 Overall Business Health Score")

health_score = 100

# Revenue Growth Impact
if forecast_growth < 0:
    health_score -= 20
elif forecast_growth < 5:
    health_score -= 10

# Churn Impact
if customers > 0:
    churn_rate = (high_risk / customers) * 100
else:
    churn_rate = 0

if churn_rate > 30:
    health_score -= 25
elif churn_rate > 15:
    health_score -= 15
elif churn_rate > 5:
    health_score -= 5

# Inventory Impact
if products > 0:
    reorder_rate = (reorder / products) * 100
else:
    reorder_rate = 0

if reorder_rate > 30:
    health_score -= 20
elif reorder_rate > 15:
    health_score -= 10

health_score = max(0, min(100, health_score))

fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=health_score,
        title={"text": "Business Health"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "#00E5FF"},
            "steps": [
                {"range": [0, 40], "color": "#B71C1C"},
                {"range": [40, 70], "color": "#F9A825"},
                {"range": [70, 100], "color": "#2E7D32"},
            ],
        },
    )
)

fig.update_layout(
    template="plotly_dark",
    height=350,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------------
# REVENUE TREND
# --------------------------------------------------------

st.subheader("📈 Monthly Revenue Trend")

monthly = (
    sales.groupby(
        sales["InvoiceDate"].dt.to_period("M")
    )["Revenue"]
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
    color_discrete_sequence=["#00E5FF"],
)

fig.update_layout(
    height=420,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------------
# CUSTOMER & INVENTORY HEALTH
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    st.subheader("👥 Customer Health")

    customer_df = pd.DataFrame({
        "Status": [
            "Active",
            "High Risk"
        ],
        "Customers": [
            customers - high_risk,
            high_risk
        ]
    })

    fig = px.pie(
        customer_df,
        names="Status",
        values="Customers",
        hole=0.60,
        template="plotly_dark",
    )

    fig.update_layout(
        height=380,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("📦 Inventory Health")

    inventory_df = pd.DataFrame({
        "Status": [
            "Healthy",
            "Need Reorder"
        ],
        "Products": [
            products - reorder,
            reorder
        ]
    })

    fig = px.pie(
        inventory_df,
        names="Status",
        values="Products",
        hole=0.60,
        template="plotly_dark",
    )

    fig.update_layout(
        height=380,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# --------------------------------------------------------
# COMPANY PERFORMANCE SCORECARD
# --------------------------------------------------------

st.subheader("📊 Executive Performance Scorecard")

scorecard = pd.DataFrame({
    "Metric": [
        "Revenue",
        "Customers",
        "Orders",
        "Forecast",
        "Inventory",
        "Business Health"
    ],
    "Value": [
        f"${revenue:,.0f}",
        f"{customers:,}",
        f"{orders:,}",
        f"{forecast_growth:.2f}%",
        f"{reorder} Items",
        f"{health_score}/100"
    ]
})

st.dataframe(
    scorecard,
    use_container_width=True,
    hide_index=True
)

st.divider()
# --------------------------------------------------------
# AI BUSINESS ALERTS
# --------------------------------------------------------

st.subheader("🚨 AI Priority Business Alerts")

alerts = []

if forecast_growth < 0:
    alerts.append(
        ("🔴 High", "Forecast indicates declining sales. Strengthen marketing campaigns and review pricing.")
    )

if high_risk > customers * 0.20:
    alerts.append(
        ("🟠 Medium", "Large number of customers are at risk of churn. Launch customer retention campaigns.")
    )

if reorder > products * 0.15:
    alerts.append(
        ("🟡 Medium", "Several important products require restocking.")
    )

if revenue > 1000000:
    alerts.append(
        ("🟢 Good", "Revenue is performing well. Maintain inventory and customer engagement.")
    )

if len(alerts) == 0:
    alerts.append(
        ("🟢 Healthy", "Business performance is stable with no critical alerts.")
    )

for level, message in alerts:

    if "High" in level:
        st.error(f"{level} : {message}")

    elif "Medium" in level:
        st.warning(f"{level} : {message}")

    else:
        st.success(f"{level} : {message}")

st.divider()

# --------------------------------------------------------
# REVENUE OPPORTUNITIES
# --------------------------------------------------------

st.subheader("📈 Revenue Opportunities")

country_sales = (
    sales.groupby("Country")["Revenue"]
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
    color_continuous_scale="Turbo",
    title="Top Revenue Generating Countries"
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
# BUSINESS RISK ANALYSIS
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    risk = pd.DataFrame({

        "Category":[

            "Customer Churn",

            "Inventory",

            "Forecast"

        ],

        "Risk Score":[

            churn_rate,

            reorder_rate,

            abs(forecast_growth)

        ]

    })

    fig = px.bar(

        risk,

        x="Category",

        y="Risk Score",

        color="Risk Score",

        text_auto=".1f",

        template="plotly_dark",

        color_continuous_scale="Reds",

        title="Business Risk Analysis"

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

    performance = pd.DataFrame({

        "Metric":[

            "Revenue",

            "Customer Health",

            "Inventory",

            "Forecast",

            "Business Score"

        ],

        "Score":[

            min(100, revenue/10000),

            max(0,100-churn_rate),

            max(0,100-reorder_rate),

            min(100,max(0,50+forecast_growth)),

            health_score

        ]

    })

    fig = px.line_polar(

        performance,

        r="Score",

        theta="Metric",

        line_close=True,

        template="plotly_dark"

    )

    fig.update_traces(fill="toself")

    fig.update_layout(
        height=420
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# --------------------------------------------------------
# AI DECISION CARDS
# --------------------------------------------------------

st.subheader("🤖 AI Decision Center")

c1, c2, c3 = st.columns(3)

with c1:

    st.info(f"""
### 📦 Inventory

Products requiring reorder

#️⃣ **{reorder:,}**

Recommendation:

Increase stock of fast-moving products.
""")

with c2:

    st.warning(f"""
### 👥 Customers

High-risk customers

#️⃣ **{high_risk:,}**

Recommendation:

Offer loyalty rewards and personalized discounts.
""")

with c3:

    trend = "Growth 📈" if forecast_growth >= 0 else "Decline 📉"

    st.success(f"""
### 🔮 Forecast

Expected Trend

**{trend}**

Expected Growth

**{forecast_growth:.2f}%**
""")

st.divider()

# --------------------------------------------------------
# TOP 10 PRODUCTS
# --------------------------------------------------------

st.subheader("🏆 Highest Revenue Products")

top_products = (

    sales.groupby("Description")["Revenue"]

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

    color_continuous_scale="Viridis"

)

fig.update_layout(

    height=500,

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
# AI STRATEGIC RECOMMENDATIONS
# --------------------------------------------------------

st.subheader("🤖 AI Strategic Recommendations")

left, right = st.columns(2)

with left:

    st.success(f"""
### 📈 Revenue Growth

✅ Focus marketing campaigns on the highest revenue countries.

✅ Increase cross-selling and upselling opportunities.

✅ Promote top-performing products through targeted advertisements.

✅ Improve Average Order Value using bundle offers.

💰 Current Revenue

**${revenue:,.0f}**
""")

with right:

    st.warning(f"""
### 👥 Customer Retention

⚠ High Risk Customers

**{high_risk:,}**

Recommendations

• Launch loyalty rewards

• Personalized email campaigns

• Discount coupons

• Win-back campaigns

• Improve customer support
""")

st.divider()

# --------------------------------------------------------
# INVENTORY STRATEGY
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    st.info(f"""
### 📦 Inventory Optimization

Products requiring reorder

**{reorder:,}**

Recommendations

• Increase stock of fast-moving products

• Reduce slow-moving inventory

• Monitor ABC Class A products daily

• Maintain safety stock

• Review supplier lead time
""")

with right:

    trend = "Increase 📈" if forecast_growth >= 0 else "Decrease 📉"

    st.success(f"""
### 🔮 Forecast Planning

Expected Demand

**{trend}**

Forecast Growth

**{forecast_growth:.2f}%**

Recommendations

• Adjust procurement

• Prepare warehouse capacity

• Schedule inventory replenishment

• Allocate marketing budget accordingly
""")

st.divider()

# --------------------------------------------------------
# BUSINESS OPPORTUNITY MATRIX
# --------------------------------------------------------

st.subheader("🎯 Business Opportunity Matrix")

opportunities = pd.DataFrame({

    "Area":[
        "Revenue",
        "Customer Retention",
        "Inventory",
        "Forecast",
        "Marketing"
    ],

    "Potential":[
        95,
        88,
        82,
        90,
        85
    ]

})

fig = px.bar(

    opportunities,

    x="Area",

    y="Potential",

    color="Potential",

    text_auto=True,

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="Growth Opportunity Score"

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
# PRIORITY ACTION MATRIX
# --------------------------------------------------------

st.subheader("🚀 AI Priority Action Matrix")

priority = pd.DataFrame({

    "Priority":[
        "Retain High Risk Customers",
        "Restock A-Class Products",
        "Increase Marketing",
        "Forecast Planning",
        "Expand High Revenue Markets"
    ],

    "Impact":[95,92,90,88,85],

    "Urgency":[98,94,80,75,70]

})

fig = px.scatter(

    priority,

    x="Urgency",

    y="Impact",

    size="Impact",

    color="Priority",

    template="plotly_dark",

    text="Priority",

    title="Impact vs Urgency"

)

fig.update_traces(

    textposition="top center"

)

fig.update_layout(

    height=550,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    showlegend=False

)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# --------------------------------------------------------
# EXECUTIVE AI INSIGHTS
# --------------------------------------------------------

st.subheader("🧠 Executive AI Insights")

col1, col2, col3 = st.columns(3)

with col1:

    st.success(f"""
### 💰 Revenue

Current Revenue

**${revenue:,.0f}**

Business Health

**{health_score}/100**
""")

with col2:

    st.warning(f"""
### 👥 Customer

Total Customers

**{customers:,}**

High Risk

**{high_risk:,}**
""")

with col3:

    st.info(f"""
### 📦 Inventory

Products

**{products:,}**

Need Reorder

**{reorder:,}**
""")

st.divider()
# --------------------------------------------------------
# EXECUTIVE SUMMARY
# --------------------------------------------------------

st.subheader("📋 Executive Summary")

summary = pd.DataFrame({

    "Business Metric": [
        "Total Revenue",
        "Total Orders",
        "Customers",
        "Products",
        "Business Health",
        "Forecast Growth",
        "High Risk Customers",
        "Products to Reorder"
    ],

    "Value": [
        f"${revenue:,.0f}",
        f"{orders:,}",
        f"{customers:,}",
        f"{products:,}",
        f"{health_score}/100",
        f"{forecast_growth:.2f}%",
        f"{high_risk:,}",
        f"{reorder:,}"
    ]

})

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

st.divider()

# --------------------------------------------------------
# CEO ACTION PLAN
# --------------------------------------------------------

st.subheader("👨‍💼 CEO 30-60-90 Day Action Plan")

plan = pd.DataFrame({

    "Timeline":[
        "Next 30 Days",
        "Next 60 Days",
        "Next 90 Days"
    ],

    "Primary Goal":[
        "Retain Customers",
        "Improve Inventory",
        "Scale Business"
    ],

    "Recommended Actions":[
        "Launch retention offers, loyalty rewards and email campaigns.",
        "Restock Class-A products, reduce slow-moving inventory.",
        "Expand into high-performing markets and increase marketing."
    ]

})

st.dataframe(
    plan,
    use_container_width=True,
    hide_index=True
)

st.divider()

# --------------------------------------------------------
# FINAL AI RECOMMENDATIONS
# --------------------------------------------------------

st.subheader("🤖 Final AI Recommendations")

recommendations = [

    "📈 Increase marketing investment in top-performing countries.",

    "👥 Prioritize retention of high-risk customers with personalized campaigns.",

    "📦 Replenish high-demand products before stock-outs occur.",

    "💰 Promote premium and best-selling products to increase Average Order Value.",

    "📊 Review sales performance every month using dashboard KPIs.",

    "🔮 Use forecast results for procurement and inventory planning.",

    "🌍 Expand operations in countries generating the highest revenue.",

    "⚡ Continuously monitor churn prediction to reduce customer loss."

]

for rec in recommendations:
    st.success(rec)

st.divider()

# --------------------------------------------------------
# DOWNLOAD BUSINESS REPORT
# --------------------------------------------------------

st.subheader("📥 Export Executive Report")

export_report = summary.copy()

csv = export_report.to_csv(index=False).encode("utf-8")

st.download_button(

    "⬇️ Download Business Summary",

    data=csv,

    file_name="business_recommendation_report.csv",

    mime="text/csv"

)

st.divider()

# --------------------------------------------------------
# DASHBOARD CONCLUSION
# --------------------------------------------------------

st.subheader("🎯 AI Business Conclusion")

if health_score >= 85:

    st.success("""
### Excellent Business Performance

The business is performing exceptionally well.

✔ Strong revenue performance

✔ Healthy customer base

✔ Positive growth outlook

✔ Inventory under control

Recommendation:
Continue expanding into profitable markets while maintaining customer loyalty.
""")

elif health_score >= 70:

    st.info("""
### Good Business Performance

Overall performance is healthy, but there are opportunities for improvement.

Focus Areas:

• Reduce customer churn

• Improve demand forecasting

• Optimize inventory levels

• Increase marketing efficiency
""")

else:

    st.error("""
### Immediate Attention Required

Business indicators suggest increased operational risk.

Priority Actions:

• Improve customer retention

• Review inventory strategy

• Increase sales initiatives

• Closely monitor forecast trends
""")

st.divider()

# --------------------------------------------------------
# PROJECT OVERVIEW
# --------------------------------------------------------

st.subheader("🏆 NeuralRetail AI Platform")

st.markdown(f"""
### Modules Included

✅ Dashboard Overview

✅ Dataset Overview

✅ Sales Analytics

✅ Customer Analytics

✅ Churn Prediction

✅ Inventory Dashboard

✅ Inventory Optimization

✅ Sales Forecasting

✅ AI Business Recommendation

---

### Overall Business Health Score

# **{health_score}/100**

NeuralRetail AI integrates machine learning, forecasting,
customer analytics and inventory optimization to support
data-driven retail business decisions.
""")

st.divider()

st.caption("© NeuralRetail AI | Business Recommendation Dashboard")
