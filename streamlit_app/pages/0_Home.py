import streamlit as st
from pathlib import Path
import base64
import pandas as pd
import plotly.express as px

# ==============================
# PAGE CONFIG
# ==============================

st.set_page_config(
    page_title="NeuralRetail AI",
    page_icon="🛍️",
    layout="wide"
)

# ==============================
# LOAD CSS
# ==============================

css_path = Path(__file__).parent.parent / "style.css"

if css_path.exists():
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ==============================
# HERO
# ==============================

st.markdown("""
<div class='glass'>

<h1 class='main-title'>
🛍️ NeuralRetail AI
</h1>

<p class='sub-title'>
AI-Powered Retail Analytics Platform for Sales, Customer Intelligence,
Demand Forecasting, Inventory Optimization and Business Recommendation.
</p>

</div>
""", unsafe_allow_html=True)

st.write("")

# ==============================
# KPI CARDS
# ==============================

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown("""
    <div class='metric-card'>
    <div class='metric-title'>💰 Revenue</div>
    <div class='metric-value'>$8.91M</div>
    <div class='metric-change'>▲ 14.2%</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class='metric-card'>
    <div class='metric-title'>📦 Orders</div>
    <div class='metric-value'>541K</div>
    <div class='metric-change'>▲ 9.8%</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class='metric-card'>
    <div class='metric-title'>👥 Customers</div>
    <div class='metric-value'>4.3K</div>
    <div class='metric-change'>▲ 7.4%</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown("""
    <div class='metric-card'>
    <div class='metric-title'>🤖 AI Accuracy</div>
    <div class='metric-value'>96.8%</div>
    <div class='metric-change'>Excellent</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.write("")


# ==============================
# SAMPLE CHARTS FOR HOME PAGE
# ==============================

sales_trend = pd.DataFrame({
    'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    'Revenue': [1.2, 1.5, 1.8, 2.1, 2.4, 2.8]
})

country_sales = pd.DataFrame({
    'Country': ['UK', 'Germany', 'France', 'USA', 'Spain'],
    'Sales': [3.2, 2.5, 1.8, 1.4, 1.1]
})

c1, c2 = st.columns(2)

with c1:
    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.subheader("📈 Revenue Trend")
    fig = px.line(
        sales_trend,
        x='Month',
        y='Revenue',
        markers=True,
        color_discrete_sequence=['#60A5FA']
    )
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=30, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with c2:
    st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
    st.subheader("🌍 Sales by Country")
    fig = px.bar(
        country_sales,
        x='Country',
        y='Sales',
        color='Country',
        color_discrete_sequence=px.colors.qualitative.Bold
    )
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=20, r=20, t=30, b=20),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ==============================
# QUICK NAVIGATION
# ==============================

st.markdown("<h2 class='section-title'>🚀 Quick Navigation</h2>", unsafe_allow_html=True)

nav1, nav2, nav3 = st.columns(3)

with nav1:
    st.markdown("""
    <div class='glass'>
    <h4>💰 Sales Dashboard</h4>
    <p>Analyze revenue, products, countries, and monthly trends.</p>
    </div>
    """, unsafe_allow_html=True)

with nav2:
    st.markdown("""
    <div class='glass'>
    <h4>👥 Customer Dashboard</h4>
    <p>Explore customer behavior, RFM analysis, and churn insights.</p>
    </div>
    """, unsafe_allow_html=True)

with nav3:
    st.markdown("""
    <div class='glass'>
    <h4>📦 Inventory Dashboard</h4>
    <p>Track stock levels, demand forecasting, and optimization.</p>
    </div>
    """, unsafe_allow_html=True)

    
# ==============================
# ABOUT PROJECT
# ==============================

st.markdown("<h2 class='section-title'>📌 About NeuralRetail AI</h2>", unsafe_allow_html=True)

st.markdown("""
<div class='glass'>

NeuralRetail AI is an advanced Retail Analytics platform developed using
Machine Learning and Data Analytics techniques.

The system transforms raw retail transactions into valuable business insights
through interactive dashboards, predictive analytics, customer segmentation,
inventory optimization and intelligent recommendations.

</div>
""", unsafe_allow_html=True)

st.write("")

# ==============================
# FEATURES
# ==============================

st.markdown("<h2 class='section-title'>🚀 AI Features</h2>", unsafe_allow_html=True)

col1,col2,col3=st.columns(3)

with col1:

    st.markdown("""
<div class='glass'>

### 📊 Sales Analytics

✔ Revenue Analysis

✔ Product Performance

✔ Country Analysis

✔ Monthly Trends

✔ Profit Insights

</div>
""",unsafe_allow_html=True)

with col2:

    st.markdown("""
<div class='glass'>

### 👥 Customer Intelligence

✔ RFM Analysis

✔ Customer Segmentation

✔ Purchase Behaviour

✔ Lifetime Value

✔ Churn Detection

</div>
""",unsafe_allow_html=True)

with col3:

    st.markdown("""
<div class='glass'>

### 🤖 AI Models

✔ Forecasting

✔ Churn Prediction

✔ Inventory Optimization

✔ Business Recommendation

✔ Smart Analytics

</div>
""",unsafe_allow_html=True)

st.write("")
st.write("")

# ==============================
# WORKFLOW
# ==============================

st.markdown("<h2 class='section-title'>⚙ Project Workflow</h2>",unsafe_allow_html=True)

st.markdown("""

<div class='glass'>

1️⃣ Data Collection

⬇

2️⃣ Data Cleaning

⬇

3️⃣ Feature Engineering

⬇

4️⃣ Exploratory Data Analysis

⬇

5️⃣ Machine Learning

⬇

6️⃣ Forecasting

⬇

7️⃣ Business Recommendation

⬇

8️⃣ Interactive Dashboard

</div>

""",unsafe_allow_html=True)

# ==============================
# TECHNOLOGY STACK
# ==============================

st.write("")
st.markdown("<h2 class='section-title'>🛠️ Technology Stack</h2>", unsafe_allow_html=True)

t1, t2, t3, t4 = st.columns(4)

with t1:
    st.markdown("""
    <div class='glass'>
    <h4>🐍 Python</h4>
    <p>Core Programming Language</p>
    </div>
    """, unsafe_allow_html=True)

with t2:
    st.markdown("""
    <div class='glass'>
    <h4>📊 Streamlit</h4>
    <p>Interactive Dashboard</p>
    </div>
    """, unsafe_allow_html=True)

with t3:
    st.markdown("""
    <div class='glass'>
    <h4>🤖 Scikit-learn</h4>
    <p>Machine Learning Models</p>
    </div>
    """, unsafe_allow_html=True)

with t4:
    st.markdown("""
    <div class='glass'>
    <h4>📈 Plotly</h4>
    <p>Interactive Visualizations</p>
    </div>
    """, unsafe_allow_html=True)

# ==============================
# DATASET SUMMARY
# ==============================

st.write("")
st.markdown("<h2 class='section-title'>🗂️ Dataset Summary</h2>", unsafe_allow_html=True)

d1, d2, d3, d4 = st.columns(4)

d1.metric("Transactions", "541,909")
d2.metric("Products", "4,070")
d3.metric("Customers", "4,372")
d4.metric("Countries", "38")

# ==============================
# DASHBOARD MODULES
# ==============================

st.write("")
st.markdown("<h2 class='section-title'>📚 Dashboard Modules</h2>", unsafe_allow_html=True)

modules = [
    "📊 Dashboard Overview",
    "📂 Dataset Overview",
    "💰 Sales Dashboard",
    "👥 Customer Dashboard",
    "🤖 Churn Prediction",
    "📈 Forecast Dashboard",
    "📦 Inventory Dashboard",
    "⚙ Inventory Optimization",
    "💡 Business Recommendations",
]

cols = st.columns(3)

for i, module in enumerate(modules):
    with cols[i % 3]:
        st.markdown(
            f"""
            <div class='glass'>
            <h4>{module}</h4>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==============================
# WHY NEURALRETAIL AI
# ==============================

st.write("")
st.markdown("<h2 class='section-title'>⭐ Why NeuralRetail AI?</h2>", unsafe_allow_html=True)

st.markdown("""
<div class='glass'>

✔ End-to-End Retail Analytics

✔ Interactive Streamlit Dashboard

✔ Business Intelligence & KPI Tracking

✔ Customer Segmentation using RFM Analysis

✔ Churn Prediction with Machine Learning

✔ Inventory Optimization

✔ Sales Forecasting

✔ Actionable Business Recommendations

✔ Clean & Modern User Interface

</div>
""", unsafe_allow_html=True)

# ==============================
# FOOTER
# ==============================

st.write("")
st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:gray; padding:10px;">
        <h4>🛍️ NeuralRetail AI</h4>
        <p>AI-Powered Retail Analytics & Business Intelligence Platform</p>
        <p>Built with ❤️ using Streamlit, Plotly, Pandas & Scikit-learn</p>
    </div>
    """,
    unsafe_allow_html=True,
)