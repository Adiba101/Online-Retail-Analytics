import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------

st.title("🎯 Inventory Optimization Dashboard")
st.caption(
    "AI-powered inventory optimization and stock decision support."
)

# --------------------------------------------------------
# LOAD DATA
# --------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "product_inventory.csv"
)


@st.cache_data
def load_data():

    if not DATA_PATH.exists():

        st.error(f"Inventory file not found:\n{DATA_PATH}")

        return pd.DataFrame()

    return pd.read_csv(DATA_PATH)


inventory = load_data()

if inventory.empty:
    st.stop()

# --------------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------------

st.sidebar.header("🎯 Optimization Filters")

abc_filter = st.sidebar.multiselect(

    "ABC Category",

    sorted(inventory["ABC_Class"].unique()),

    default=sorted(
        inventory["ABC_Class"].unique()
    )

)

inventory = inventory[
    inventory["ABC_Class"].isin(abc_filter)
]

action_filter = st.sidebar.multiselect(

    "Recommended Action",

    sorted(inventory["Action"].unique()),

    default=sorted(
        inventory["Action"].unique()
    )

)

inventory = inventory[
    inventory["Action"].isin(action_filter)
]

demand_filter = st.sidebar.multiselect(

    "Demand Level",

    sorted(inventory["DemandLevel"].unique()),

    default=sorted(
        inventory["DemandLevel"].unique()
    )

)

inventory = inventory[
    inventory["DemandLevel"].isin(
        demand_filter
    )
]

# --------------------------------------------------------
# KPI VALUES
# --------------------------------------------------------

total_products = len(inventory)

total_revenue = inventory["TotalRevenue"].sum()

avg_velocity = inventory["DailyVelocity"].mean()

reorder_products = len(

    inventory[
        inventory["Action"] == "🔴 Reorder"
    ]

)

maintain_products = len(

    inventory[
        inventory["Action"] == "🟢 Maintain"
    ]

)

review_products = len(

    inventory[
        inventory["Action"] == "🟡 Review"
    ]

)

health_score = (

    maintain_products

    /

    total_products

    * 100

    if total_products > 0

    else 0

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

    "💰 Revenue",

    f"${total_revenue:,.0f}"

)

row1[2].metric(

    "📈 Avg Daily Velocity",

    f"{avg_velocity:.2f}"

)

row2 = st.columns(3)

row2[0].metric(

    "🔴 Reorder",

    reorder_products

)

row2[1].metric(

    "🟢 Maintain",

    maintain_products

)

row2[2].metric(

    "🟡 Review",

    review_products

)

st.divider()

# --------------------------------------------------------
# INVENTORY HEALTH GAUGE
# --------------------------------------------------------

fig = go.Figure(

    go.Indicator(

        mode="gauge+number",

        value=health_score,

        title={

            "text":"Inventory Health Score"

        },

        gauge={

            "axis":{

                "range":[0,100]

            },

            "bar":{

                "color":"limegreen"

            },

            "steps":[

                {

                    "range":[0,50],

                    "color":"crimson"

                },

                {

                    "range":[50,75],

                    "color":"gold"

                },

                {

                    "range":[75,100],

                    "color":"green"

                }

            ]

        }

    )

)

fig.update_layout(

    height=350,

    template="plotly_dark",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(

    fig,

    use_container_width=True

)

st.divider()

# --------------------------------------------------------
# ACTION DISTRIBUTION
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    action_counts = (

        inventory["Action"]

        .value_counts()

        .reset_index()

    )

    action_counts.columns = [

        "Action",

        "Products"

    ]

    fig = px.pie(

        action_counts,

        names="Action",

        values="Products",

        hole=0.60,

        template="plotly_dark",

        title="🎯 Recommended Actions"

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

    fig = px.bar(

        action_counts,

        x="Action",

        y="Products",

        color="Products",

        template="plotly_dark",

        color_continuous_scale="Turbo",

        title="📦 Action Summary"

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
# PRIORITY SCORE
# --------------------------------------------------------

top_priority = (

    inventory

    .sort_values(

        "PriorityScore",

        ascending=False

    )

    .head(15)

)

fig = px.bar(

    top_priority,

    x="Description",

    y="PriorityScore",

    color="PriorityScore",

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="⭐ Highest Priority Products"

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
# ABC ANALYSIS
# --------------------------------------------------------

st.subheader("⭐ ABC Inventory Analysis")

left, right = st.columns(2)

with left:

    abc_count = (
        inventory["ABC_Class"]
        .value_counts()
        .reset_index()
    )

    abc_count.columns = [
        "ABC Class",
        "Products"
    ]

    fig = px.pie(
        abc_count,
        names="ABC Class",
        values="Products",
        hole=0.60,
        template="plotly_dark",
        title="ABC Product Distribution",
        color="ABC Class",
        color_discrete_map={
            "A": "#00E676",
            "B": "#FFC107",
            "C": "#F44336"
        }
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

    abc_revenue = (

        inventory.groupby("ABC_Class")["TotalRevenue"]

        .sum()

        .reset_index()

    )

    fig = px.bar(

        abc_revenue,

        x="ABC_Class",

        y="TotalRevenue",

        color="TotalRevenue",

        template="plotly_dark",

        color_continuous_scale="Turbo",

        title="Revenue by ABC Category"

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
# DEMAND & REVENUE LEVELS
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    demand = (

        inventory["DemandLevel"]

        .value_counts()

        .reset_index()

    )

    demand.columns = [

        "Demand Level",

        "Products"

    ]

    fig = px.bar(

        demand,

        x="Demand Level",

        y="Products",

        color="Products",

        template="plotly_dark",

        color_continuous_scale="Viridis",

        title="📈 Demand Level Distribution"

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

    revenue = (

        inventory["RevenueLevel"]

        .value_counts()

        .reset_index()

    )

    revenue.columns = [

        "Revenue Level",

        "Products"

    ]

    fig = px.bar(

        revenue,

        x="Revenue Level",

        y="Products",

        color="Products",

        template="plotly_dark",

        color_continuous_scale="Plasma",

        title="💰 Revenue Level Distribution"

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
# DEMAND VS REVENUE
# --------------------------------------------------------

fig = px.scatter(

    inventory,

    x="DailyVelocity",

    y="TotalRevenue",

    size="OrderCount",

    color="ABC_Class",

    hover_name="Description",

    template="plotly_dark",

    title="💎 Daily Velocity vs Revenue",

    color_discrete_map={
        "A": "#00E676",
        "B": "#FFC107",
        "C": "#F44336"
    }

)

fig.update_layout(

    height=550,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# --------------------------------------------------------
# TOP REORDER PRODUCTS
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    reorder = (

        inventory[
            inventory["ReorderFlag"] == True
        ]

        .sort_values(
            "PriorityScore",
            ascending=False
        )

        .head(15)

    )

    fig = px.bar(

        reorder,

        x="PriorityScore",

        y="Description",

        orientation="h",

        color="PriorityScore",

        template="plotly_dark",

        color_continuous_scale="Reds",

        title="🚨 Products Needing Reorder"

    )

    fig.update_layout(

        height=500,

        yaxis=dict(
            categoryorder="total ascending"
        ),

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )



with right:

    top_revenue = (

        inventory

        .sort_values(

            "TotalRevenue",

            ascending=False

        )

        .head(15)

    )

    fig = px.bar(

        top_revenue,

        x="TotalRevenue",

        y="Description",

        orientation="h",

        color="TotalRevenue",

        template="plotly_dark",

        color_continuous_scale="Turbo",

        title="🏆 Highest Revenue Products"

    )

    fig.update_layout(

        height=500,

        yaxis=dict(
            categoryorder="total ascending"
        ),

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# --------------------------------------------------------
# TOP DEMAND PRODUCTS
# --------------------------------------------------------

top_velocity = (

    inventory

    .sort_values(

        "DailyVelocity",

        ascending=False

    )

    .head(20)

)

fig = px.bar(

    top_velocity,

    x="Description",

    y="DailyVelocity",

    color="DailyVelocity",

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="🔥 Highest Daily Demand Products"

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
# REORDER ACTION CENTER
# --------------------------------------------------------

st.subheader("🚨 AI Reorder Action Center")

reorder_table = (

    inventory[
        inventory["ReorderFlag"] == True
    ]

    .sort_values(
        "PriorityScore",
        ascending=False
    )

    [[
        "StockCode",
        "Description",
        "ABC_Class",
        "DemandLevel",
        "DailyVelocity",
        "RecentQty",
        "PriorityScore",
        "Action"
    ]]

)

st.dataframe(
    reorder_table,
    use_container_width=True,
    height=350
)

st.divider()

# --------------------------------------------------------
# HIGH PRIORITY PRODUCTS
# --------------------------------------------------------

st.subheader("⭐ Highest Priority Products")

priority = (

    inventory

    .sort_values(
        "PriorityScore",
        ascending=False
    )

    .head(20)

)

st.dataframe(
    priority[
        [
            "StockCode",
            "Description",
            "ABC_Class",
            "PriorityScore",
            "DailyVelocity",
            "TotalRevenue",
            "Action"
        ]
    ],
    use_container_width=True,
    height=350
)

st.divider()

# --------------------------------------------------------
# INVENTORY HEALTH REPORT
# --------------------------------------------------------

st.subheader("📈 Inventory Health Report")

total = len(inventory)

healthy = (
    inventory["Action"] == "🟢 Maintain"
).sum()

reorder = (
    inventory["Action"] == "🔴 Reorder"
).sum()

review = (
    inventory["Action"] == "🟡 Review"
).sum()

monitor = (
    inventory["Action"] == "🔵 Monitor"
).sum()

health = (
    healthy / total * 100
) if total else 0

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "🟢 Healthy",
    healthy
)

c2.metric(
    "🔴 Reorder",
    reorder
)

c3.metric(
    "🟡 Review",
    review
)

c4.metric(
    "🔵 Monitor",
    monitor
)

st.progress(
    health / 100
)

st.caption(
    f"Inventory Health Score : {health:.1f}%"
)

st.divider()

# --------------------------------------------------------
# EXECUTIVE SUMMARY
# --------------------------------------------------------

st.subheader("📋 Executive Summary")

left, right = st.columns(2)

top_product = inventory.sort_values(
    "PriorityScore",
    ascending=False
).iloc[0]

best_revenue = inventory.sort_values(
    "TotalRevenue",
    ascending=False
).iloc[0]

fast_product = inventory.sort_values(
    "DailyVelocity",
    ascending=False
).iloc[0]

with left:

    st.success(f"""

### 📊 Inventory Overview

📦 Products Analysed:
**{total:,}**

💰 Total Revenue:
**${inventory['TotalRevenue'].sum():,.0f}**

📈 Average Daily Velocity:
**{inventory['DailyVelocity'].mean():.2f}**

⭐ Highest Priority Product:
**{top_product['Description']}**

""")

with right:

    st.info(f"""

### 🏆 Top Performers

💰 Highest Revenue Product:
**{best_revenue['Description']}**

🔥 Highest Daily Demand:
**{fast_product['Description']}**

🔴 Products Requiring Reorder:
**{reorder}**

📦 Inventory Health:
**{health:.1f}%**

""")

st.divider()

# --------------------------------------------------------
# AI RECOMMENDATIONS
# --------------------------------------------------------

st.subheader("🤖 AI Inventory Recommendations")

recommendations = []

if reorder > 0:
    recommendations.append(
        f"🔴 Reorder {reorder} high-priority products immediately."
    )

if review > 0:
    recommendations.append(
        f"🟡 Review {review} low-performing products for promotion or bundling."
    )

if healthy > total * 0.70:
    recommendations.append(
        "🟢 Inventory is generally healthy. Continue monitoring demand trends."
    )

a_products = (
    inventory["ABC_Class"] == "A"
).sum()

recommendations.append(
    f"⭐ Focus inventory planning on {a_products} Category A products."
)

recommendations.append(
    "📈 Track Daily Velocity weekly to avoid stock shortages."
)

recommendations.append(
    "💰 Prioritize high-revenue products when allocating warehouse space."
)

for rec in recommendations:
    st.info(rec)

st.divider()

# --------------------------------------------------------
# COMPLETE INVENTORY TABLE
# --------------------------------------------------------

st.subheader("📋 Complete Inventory Database")

display_cols = [
    "StockCode",
    "Description",
    "ABC_Class",
    "DemandLevel",
    "RevenueLevel",
    "DailyVelocity",
    "TotalRevenue",
    "RecentQty",
    "PriorityScore",
    "Action"
]

st.dataframe(
    inventory[display_cols]
    .sort_values(
        "PriorityScore",
        ascending=False
    ),
    use_container_width=True,
    height=450
)

st.divider()

st.caption("© NeuralRetail AI | Inventory Optimization Dashboard")

