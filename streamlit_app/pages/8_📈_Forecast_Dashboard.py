import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------

st.set_page_config(
    page_title="Forecast Dashboard",
    page_icon="📈",
    layout="wide"
)

st.title("📈 AI Sales Forecast Dashboard")
st.caption("Predict future sales using Prophet, ARIMA and SARIMA models.")

# --------------------------------------------------------
# FILE PATHS
# --------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

FORECAST_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "forecast_results.csv"
)

# --------------------------------------------------------
# LOAD FORECAST DATA
# --------------------------------------------------------

@st.cache_data
def load_forecast():

    if not FORECAST_FILE.exists():

        st.error(
            f"Forecast file not found:\n{FORECAST_FILE}"
        )

        return pd.DataFrame()

    df = pd.read_csv(FORECAST_FILE)

    df["Date"] = pd.to_datetime(df["Date"])

    return df


forecast = load_forecast()

if forecast.empty:
    st.stop()

# --------------------------------------------------------
# SIDEBAR
# --------------------------------------------------------

st.sidebar.header("⚙ Forecast Settings")

models = [
    "Prophet",
    "ARIMA",
    "SARIMA"
]

selected_models = st.sidebar.multiselect(

    "Forecast Models",

    models,

    default=models

)

show_actual = st.sidebar.checkbox(

    "Show Actual Revenue",

    value=True

)

# --------------------------------------------------------
# KPI VALUES
# --------------------------------------------------------

latest_actual = forecast["Actual"].iloc[-1]

avg_prediction = (

    forecast[["Prophet", "ARIMA", "SARIMA"]]

    .mean(axis=1)

    .iloc[-1]

)

growth = (

    (avg_prediction - latest_actual)

    / latest_actual

) * 100

prophet_error = (
    abs(forecast["Prophet"] - forecast["Actual"]).mean()
)

arima_error = (
    abs(forecast["ARIMA"] - forecast["Actual"]).mean()
)

sarima_error = (
    abs(forecast["SARIMA"] - forecast["Actual"]).mean()
)

errors = {

    "Prophet": prophet_error,

    "ARIMA": arima_error,

    "SARIMA": sarima_error

}

best_model = min(errors, key=errors.get)

# --------------------------------------------------------
# KPI CARDS
# --------------------------------------------------------

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Latest Revenue",
    f"${latest_actual:,.0f}"
)

c2.metric(
    "📈 Avg Forecast",
    f"${avg_prediction:,.0f}"
)

c3.metric(
    "🚀 Growth",
    f"{growth:.2f}%"
)

c4.metric(
    "🏆 Best Model",
    best_model
)

st.divider()
# --------------------------------------------------------
# FORECAST COMPARISON CHART
# --------------------------------------------------------

st.subheader("📊 Revenue Forecast Comparison")

fig = go.Figure()

if show_actual:

    fig.add_trace(

        go.Scatter(

            x=forecast["Date"],

            y=forecast["Actual"],

            mode="lines+markers",

            name="Actual",

            line=dict(color="#00E5FF", width=4)

        )

    )

if "Prophet" in selected_models:

    fig.add_trace(

        go.Scatter(

            x=forecast["Date"],

            y=forecast["Prophet"],

            mode="lines+markers",

            name="Prophet",

            line=dict(color="#4CAF50", width=3)

        )

    )

if "ARIMA" in selected_models:

    fig.add_trace(

        go.Scatter(

            x=forecast["Date"],

            y=forecast["ARIMA"],

            mode="lines+markers",

            name="ARIMA",

            line=dict(color="#FFC107", width=3)

        )

    )

if "SARIMA" in selected_models:

    fig.add_trace(

        go.Scatter(

            x=forecast["Date"],

            y=forecast["SARIMA"],

            mode="lines+markers",

            name="SARIMA",

            line=dict(color="#E91E63", width=3)

        )

    )

fig.update_layout(

    template="plotly_dark",

    height=520,

    hovermode="x unified",

    title="📈 Actual Revenue vs Forecast Models",

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="rgba(0,0,0,0)",

    legend=dict(

        orientation="h",

        y=1.08,

        x=0.20

    )

)

st.plotly_chart(

    fig,

    use_container_width=True

)

st.divider()

# --------------------------------------------------------
# INDIVIDUAL MODEL CHARTS
# --------------------------------------------------------

left, right = st.columns(2)

with left:

    fig = px.line(

        forecast,

        x="Date",

        y=["Actual", "Prophet"],

        markers=True,

        template="plotly_dark",

        title="🔮 Prophet Forecast"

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

    fig = px.line(

        forecast,

        x="Date",

        y=["Actual", "ARIMA"],

        markers=True,

        template="plotly_dark",

        title="📊 ARIMA Forecast"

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
# SARIMA CHART
# --------------------------------------------------------

fig = px.line(

    forecast,

    x="Date",

    y=["Actual", "SARIMA"],

    markers=True,

    template="plotly_dark",

    title="📈 SARIMA Forecast"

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
# MODEL PERFORMANCE ANALYSIS
# --------------------------------------------------------

from sklearn.metrics import mean_absolute_error, mean_squared_error
import numpy as np

st.subheader("🎯 Forecast Model Performance")

# MAE
prophet_mae = mean_absolute_error(
    forecast["Actual"],
    forecast["Prophet"]
)

arima_mae = mean_absolute_error(
    forecast["Actual"],
    forecast["ARIMA"]
)

sarima_mae = mean_absolute_error(
    forecast["Actual"],
    forecast["SARIMA"]
)

# RMSE
prophet_rmse = np.sqrt(
    mean_squared_error(
        forecast["Actual"],
        forecast["Prophet"]
    )
)

arima_rmse = np.sqrt(
    mean_squared_error(
        forecast["Actual"],
        forecast["ARIMA"]
    )
)

sarima_rmse = np.sqrt(
    mean_squared_error(
        forecast["Actual"],
        forecast["SARIMA"]
    )
)

c1, c2, c3 = st.columns(3)

c1.metric(
    "🔮 Prophet MAE",
    f"{prophet_mae:,.0f}"
)

c2.metric(
    "📊 ARIMA MAE",
    f"{arima_mae:,.0f}"
)

c3.metric(
    "📈 SARIMA MAE",
    f"{sarima_mae:,.0f}"
)

st.divider()

# --------------------------------------------------------
# RMSE KPI
# --------------------------------------------------------

c1, c2, c3 = st.columns(3)

c1.metric(
    "🔮 Prophet RMSE",
    f"{prophet_rmse:,.0f}"
)

c2.metric(
    "📊 ARIMA RMSE",
    f"{arima_rmse:,.0f}"
)

c3.metric(
    "📈 SARIMA RMSE",
    f"{sarima_rmse:,.0f}"
)

st.divider()

# --------------------------------------------------------
# MODEL RANKING
# --------------------------------------------------------

ranking = pd.DataFrame({

    "Model": [
        "Prophet",
        "ARIMA",
        "SARIMA"
    ],

    "MAE": [
        prophet_mae,
        arima_mae,
        sarima_mae
    ],

    "RMSE": [
        prophet_rmse,
        arima_rmse,
        sarima_rmse
    ]

})

ranking = ranking.sort_values("RMSE")

st.subheader("🏆 Forecast Model Ranking")

st.dataframe(
    ranking,
    use_container_width=True,
    hide_index=True
)

st.divider()

# --------------------------------------------------------
# RMSE COMPARISON
# --------------------------------------------------------

fig = px.bar(

    ranking,

    x="Model",

    y="RMSE",

    color="RMSE",

    text_auto=".0f",

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="📊 RMSE Comparison"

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
# FORECAST ERROR
# --------------------------------------------------------

forecast["Prophet Error"] = (
    forecast["Prophet"] -
    forecast["Actual"]
)

forecast["ARIMA Error"] = (
    forecast["ARIMA"] -
    forecast["Actual"]
)

forecast["SARIMA Error"] = (
    forecast["SARIMA"] -
    forecast["Actual"]
)

errors = pd.DataFrame({

    "Model": [
        "Prophet",
        "ARIMA",
        "SARIMA"
    ],

    "Average Error": [

        forecast["Prophet Error"].abs().mean(),

        forecast["ARIMA Error"].abs().mean(),

        forecast["SARIMA Error"].abs().mean()

    ]

})

fig = px.bar(

    errors,

    x="Model",

    y="Average Error",

    color="Average Error",

    template="plotly_dark",

    color_continuous_scale="Viridis",

    title="📉 Average Forecast Error"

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
# FORECAST GROWTH ANALYSIS
# --------------------------------------------------------

forecast["Average Forecast"] = (

    forecast["Prophet"]

    + forecast["ARIMA"]

    + forecast["SARIMA"]

) / 3

forecast["Growth %"] = (

    (forecast["Average Forecast"]

    - forecast["Actual"])

    / forecast["Actual"]

) * 100

fig = px.line(

    forecast,

    x="Date",

    y="Growth %",

    markers=True,

    template="plotly_dark",

    title="📈 Forecast Growth Trend"

)

fig.update_traces(
    line_color="#00E5FF",
    line_width=4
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
# EXECUTIVE SUMMARY
# --------------------------------------------------------

st.subheader("📌 Executive Forecast Summary")

avg_forecast = (
    forecast["Prophet"] +
    forecast["ARIMA"] +
    forecast["SARIMA"]
) / 3

forecast["AverageForecast"] = avg_forecast

forecast["Growth %"] = (
    (forecast["AverageForecast"] - forecast["Actual"])
    / forecast["Actual"]
) * 100

highest_month = forecast.loc[
    forecast["AverageForecast"].idxmax(),
    "Date"
]

highest_value = forecast["AverageForecast"].max()

lowest_month = forecast.loc[
    forecast["AverageForecast"].idxmin(),
    "Date"
]

lowest_value = forecast["AverageForecast"].min()

avg_growth = forecast["Growth %"].mean()

c1, c2 = st.columns(2)

with c1:

    st.success(f"""
### 📈 Forecast Performance

• Highest Forecast Month:
**{highest_month.strftime('%B %Y')}**

• Forecast Revenue:
**${highest_value:,.0f}**

• Average Growth:
**{avg_growth:.2f}%**
""")

with c2:

    trend = "Increasing 📈" if avg_growth >= 0 else "Declining 📉"

    st.info(f"""
### 🤖 AI Observation

• Overall Trend:
**{trend}**

• Lowest Forecast:
**${lowest_value:,.0f}**

• Forecast Window:
**3 Months**
""")

st.divider()

# --------------------------------------------------------
# BUSINESS RECOMMENDATIONS
# --------------------------------------------------------

st.subheader("💡 AI Business Recommendations")

recommendations = []

if avg_growth > 10:

    recommendations = [

        "Increase inventory levels to meet expected demand.",

        "Prepare warehouse capacity for higher sales volume.",

        "Launch promotional campaigns to maximize forecasted growth.",

        "Increase procurement of high-performing products.",

        "Schedule additional staff during forecasted peak periods."

    ]

elif avg_growth > 0:

    recommendations = [

        "Maintain current inventory with moderate replenishment.",

        "Monitor demand weekly.",

        "Focus marketing budget on top-selling products.",

        "Optimize stock for Category A products.",

        "Continue monitoring forecast accuracy."

    ]

else:

    recommendations = [

        "Reduce overstocked inventory.",

        "Avoid excessive purchasing.",

        "Run discount campaigns for slow-moving products.",

        "Improve customer retention strategies.",

        "Review pricing and marketing performance."

    ]

for rec in recommendations:

    st.success("✅ " + rec)

st.divider()

# --------------------------------------------------------
# MODEL COMPARISON TABLE
# --------------------------------------------------------

st.subheader("📋 Forecast Comparison Table")

comparison = forecast.copy()

comparison["Average Forecast"] = (

    comparison["Prophet"]

    + comparison["ARIMA"]

    + comparison["SARIMA"]

) / 3

comparison["Difference"] = (

    comparison["Average Forecast"]

    - comparison["Actual"]

)

st.dataframe(

    comparison.style.format({

        "Actual": "${:,.0f}",

        "Prophet": "${:,.0f}",

        "ARIMA": "${:,.0f}",

        "SARIMA": "${:,.0f}",

        "Average Forecast": "${:,.0f}",

        "Difference": "${:,.0f}",

        "Growth %": "{:.2f}%"

    }),

    use_container_width=True,

    height=250

)

st.divider()

# --------------------------------------------------------
# AI INSIGHTS
# --------------------------------------------------------

st.subheader("🧠 AI Forecast Insights")

best_model = min(

    ["Prophet", "ARIMA", "SARIMA"],

    key=lambda model: abs(

        forecast[model].iloc[-1]

        - forecast["Actual"].iloc[-1]

    )

)

st.markdown(f"""

### 📊 Automated Analysis

- **Best Performing Model:** `{best_model}`

- **Average Forecast Revenue:** `${forecast['AverageForecast'].mean():,.0f}`

- **Average Forecast Growth:** `{forecast['Growth %'].mean():.2f}%`

- **Highest Predicted Revenue:** `${forecast['AverageForecast'].max():,.0f}`

- **Lowest Predicted Revenue:** `${forecast['AverageForecast'].min():,.0f}`

- **Models Used:** Prophet, ARIMA, SARIMA

""")

st.divider()

# --------------------------------------------------------
# DOWNLOAD SECTION
# --------------------------------------------------------

st.subheader("⬇️ Download Forecast Results")

csv = comparison.to_csv(index=False).encode("utf-8")

st.download_button(

    label="📥 Download Forecast Report",

    data=csv,

    file_name="forecast_report.csv",

    mime="text/csv"

)

st.divider()

# --------------------------------------------------------
# FOOTER
# --------------------------------------------------------

st.caption(
    "© NeuralRetail AI | Forecast Dashboard | Powered by Prophet, ARIMA & SARIMA"
)