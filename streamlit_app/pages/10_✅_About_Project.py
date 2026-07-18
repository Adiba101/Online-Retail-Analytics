import streamlit as st
import plotly.graph_objects as go

# --------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------

st.set_page_config(
    page_title="About Project",
    page_icon="📘",
    layout="wide"
)

# --------------------------------------------------------
# TITLE
# --------------------------------------------------------

st.title("📘 About NeuralRetail AI")
st.caption("Enterprise Retail Analytics & AI Decision Support Platform")

st.markdown("---")

# --------------------------------------------------------
# HERO SECTION
# --------------------------------------------------------

left, right = st.columns([2,1])

with left:

    st.markdown("""
# 🚀 NeuralRetail AI

An end-to-end Retail Analytics platform built using
Machine Learning, Time Series Forecasting and
Business Intelligence.

The platform transforms raw retail transaction data into
interactive dashboards, predictive insights and
AI-powered business recommendations.

### Version
**v1.0**

### Developed By
**Adiba Ansari**
""")

with right:

    st.info("""
### 🎯 Project Highlights

✅ Interactive Dashboards

✅ Machine Learning

✅ Forecasting

✅ Inventory Optimization

✅ Churn Prediction

✅ AI Recommendations

✅ Executive Reports
""")

st.divider()

# --------------------------------------------------------
# PROJECT OBJECTIVE
# --------------------------------------------------------

st.subheader("🎯 Project Objective")

st.markdown("""
NeuralRetail AI is designed to help retail businesses
make smarter decisions by combining data analytics,
machine learning and forecasting into one unified platform.

The project focuses on:

- 📊 Sales Performance Analysis
- 👥 Customer Analytics
- ⚠ Customer Churn Prediction
- 📦 Inventory Optimization
- 🔮 Revenue Forecasting
- 🤖 AI-Based Business Recommendations

The objective is to enable business managers,
analysts and decision-makers to quickly identify
opportunities, risks and growth strategies through
interactive dashboards.
""")

st.divider()

# --------------------------------------------------------
# TECHNOLOGY STACK
# --------------------------------------------------------

st.subheader("🛠 Technology Stack")

c1, c2, c3, c4 = st.columns(4)

with c1:

    st.success("""
### 💻 Programming

• Python

• SQL

• Jupyter Notebook
""")

with c2:

    st.info("""
### 📊 Analytics

• Pandas

• NumPy

• Plotly

• Streamlit
""")

with c3:

    st.warning("""
### 🤖 Machine Learning

• Scikit-learn

• Random Forest

• Prophet

• ARIMA

• SARIMA
""")

with c4:

    st.error("""
### 🧰 Tools

• VS Code

• GitHub

• Git

• CSV Dataset
""")

st.divider()

# --------------------------------------------------------
# PROJECT WORKFLOW
# --------------------------------------------------------

st.subheader("📂 Project Workflow")

workflow = [
    "Raw Dataset",
    "Data Cleaning",
    "Feature Engineering",
    "Exploratory Data Analysis",
    "Customer Analytics",
    "Sales Analytics",
    "Churn Prediction",
    "Inventory Optimization",
    "Forecasting",
    "Business Recommendation"
]

fig = go.Figure()

fig.add_trace(go.Sankey(

    node=dict(

        pad=20,

        thickness=25,

        label=workflow

    ),

    link=dict(

        source=list(range(len(workflow)-1)),

        target=list(range(1,len(workflow))),

        value=[1]*(len(workflow)-1)

    )

))

fig.update_layout(

    template="plotly_dark",

    height=500,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)"

)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()
# --------------------------------------------------------
# DASHBOARD MODULES
# --------------------------------------------------------

st.subheader("📊 Dashboard Modules")

modules = [
    "🏠 Dashboard Overview",
    "📁 Dataset Overview",
    "💰 Sales Dashboard",
    "👥 Customer Dashboard",
    "⚠️ Customer Churn Prediction",
    "📦 Inventory Dashboard",
    "📦 Inventory Optimization",
    "🔮 Forecast Dashboard",
    "💡 Business Recommendation"
]

col1, col2, col3 = st.columns(3)

for i, module in enumerate(modules):

    if i % 3 == 0:
        col1.success(module)

    elif i % 3 == 1:
        col2.success(module)

    else:
        col3.success(module)

st.divider()

# --------------------------------------------------------
# MACHINE LEARNING MODELS
# --------------------------------------------------------

st.subheader("🤖 Machine Learning Models")

models = {
    "Model":[
        "Random Forest",
        "ABC Analysis",
        "Prophet",
        "ARIMA",
        "SARIMA"
    ],

    "Purpose":[
        "Customer Churn Prediction",
        "Inventory Classification",
        "Revenue Forecasting",
        "Time Series Forecast",
        "Seasonal Forecast"
    ]
}

st.dataframe(
    models,
    use_container_width=True,
    hide_index=True
)

st.divider()

# --------------------------------------------------------
# KEY FEATURES
# --------------------------------------------------------

st.subheader("⭐ Key Features")

feature1, feature2 = st.columns(2)

with feature1:

    st.info("""
### 📈 Analytics

✅ Interactive KPIs

✅ Dynamic Filters

✅ Sales Analytics

✅ Customer Analytics

✅ Inventory Analysis

✅ Country-wise Insights

✅ Product Performance

✅ Revenue Analysis
""")

with feature2:

    st.success("""
### 🤖 AI Features

✅ Churn Prediction

✅ Revenue Forecasting

✅ Inventory Optimization

✅ Business Recommendation

✅ Executive Reports

✅ AI Insights

✅ Download Reports

✅ Decision Support
""")

st.divider()

# --------------------------------------------------------
# PROJECT STATISTICS
# --------------------------------------------------------

st.subheader("📈 Project Statistics")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Dashboards", "9")
k2.metric("ML Models", "5")
k3.metric("Visualizations", "40+")
k4.metric("Dataset Records", "1M+")

st.divider()

# --------------------------------------------------------
# FUTURE ENHANCEMENTS
# --------------------------------------------------------

st.subheader("🚀 Future Enhancements")

future = [
    "☁️ Cloud Deployment (AWS / Azure)",
    "📱 Mobile Responsive Dashboard",
    "🔔 Automated Email Alerts",
    "🤖 Generative AI Business Assistant",
    "📡 Real-Time Data Streaming",
    "🧠 Deep Learning Forecasting",
    "🌍 Multi-store Analytics",
    "📈 Power BI Integration"
]

for item in future:
    st.write(item)

st.divider()

# --------------------------------------------------------
# DEVELOPER PROFILE
# --------------------------------------------------------

st.subheader("👩‍💻 Developer")

left, right = st.columns([1,2])

with left:

    st.info("""
### 👤 Profile

Name

**Adiba Ansari**

Role

**Data Science Student**

Focus

Machine Learning
&
Business Analytics
""")

with right:

    st.markdown("""
### About the Developer

This project was developed to demonstrate practical
applications of Data Science, Machine Learning,
Time Series Forecasting and Business Intelligence
using a real-world Online Retail dataset.

The platform combines analytics, predictive modeling
and interactive dashboards to support data-driven
decision making for retail businesses.

It reflects an end-to-end workflow from
data preprocessing and feature engineering
to model development and executive reporting.
""")

st.divider()

# --------------------------------------------------------
# FINAL MESSAGE
# --------------------------------------------------------

st.subheader("🏆 Project Conclusion")

st.success("""
NeuralRetail AI is a complete retail analytics platform
that integrates descriptive analytics, predictive
modeling, inventory optimization and AI-driven
business recommendations into a single application.

The platform empowers decision-makers with
interactive dashboards, forecasting models,
customer intelligence and strategic insights,
helping organizations make informed,
data-driven business decisions.
""")

st.balloons()

st.markdown(
    "<h2 style='text-align:center;'>🎉 Thank You for Exploring NeuralRetail AI</h2>",
    unsafe_allow_html=True
)

st.caption("© 2026 NeuralRetail AI | Developed by Adiba Ansari")