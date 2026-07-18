import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import joblib
import os

from utils import ONLINE_RETAIL


# --------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------

st.set_page_config(
    page_title="NeuralRetail AI - Churn Prediction",
    page_icon="🔴",
    layout="wide"
)


# --------------------------------------------------------
# TITLE
# --------------------------------------------------------

st.title("🔴 Customer Churn Prediction Dashboard")

st.caption(
    "AI-powered customer retention analytics using RFM analysis and Random Forest prediction."
)



# --------------------------------------------------------
# LOAD DATA
# --------------------------------------------------------

@st.cache_data
def load_data():

    if not ONLINE_RETAIL.exists():

        st.error(
            f"Dataset not found:\n{ONLINE_RETAIL}"
        )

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
# CREATE RFM TABLE
# --------------------------------------------------------

snapshot_date = (
    df["InvoiceDate"].max()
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
        ),

        Last_Purchase=(
            "InvoiceDate",
            "max"
        )

    )

    .reset_index()

)



rfm = rfm[
    rfm["Customer ID"].notna()
]



# --------------------------------------------------------
# CREATE RFM SCORES
# --------------------------------------------------------

rfm["R_Score"] = pd.qcut(
    rfm["Recency"],
    5,
    labels=[5,4,3,2,1],
    duplicates="drop"
)


rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(
        method="first"
    ),
    5,
    labels=[1,2,3,4,5],
    duplicates="drop"
)


rfm["M_Score"] = pd.qcut(
    rfm["Monetary"],
    5,
    labels=[1,2,3,4,5],
    duplicates="drop"
)



rfm[
    [
        "R_Score",
        "F_Score",
        "M_Score"
    ]
] = rfm[
    [
        "R_Score",
        "F_Score",
        "M_Score"
    ]
].astype(int)



# --------------------------------------------------------
# CHURN CATEGORY
# --------------------------------------------------------

def churn_label(row):

    if row["Recency"] > 180:

        return "High Risk"


    elif row["Recency"] > 90:

        return "Medium Risk"


    else:

        return "Active"



rfm["Churn Risk"] = rfm.apply(
    churn_label,
    axis=1
)



# --------------------------------------------------------
# LOAD ML MODEL
# --------------------------------------------------------

model_path = "models/churn_model.pkl"


if os.path.exists(model_path):

    churn_model = joblib.load(
        model_path
    )

else:

    churn_model = None



# --------------------------------------------------------
# SIDEBAR FILTER
# --------------------------------------------------------

st.sidebar.header(
    "🎯 Customer Filters"
)


risk_filter = st.sidebar.selectbox(

    "Customer Risk",

    [
        "All Customers",
        "Active",
        "Medium Risk",
        "High Risk"
    ]

)



country_filter = st.sidebar.selectbox(

    "Country",

    [
        "All Countries"
    ]
    +
    sorted(
        df["Country"]
        .dropna()
        .unique()
        .tolist()
    )

)



filtered_rfm = rfm.copy()



if risk_filter != "All Customers":

    filtered_rfm = filtered_rfm[
        filtered_rfm["Churn Risk"]
        ==
        risk_filter
    ]



if country_filter != "All Countries":

    customers_country = df[
        df["Country"]
        ==
        country_filter
    ]["Customer ID"].unique()


    filtered_rfm = filtered_rfm[
        filtered_rfm["Customer ID"]
        .isin(customers_country)
    ]



# --------------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------------

total_customers = (
    filtered_rfm["Customer ID"]
    .nunique()
)


high_risk = filtered_rfm[
    filtered_rfm["Churn Risk"]
    ==
    "High Risk"
]


medium_risk = filtered_rfm[
    filtered_rfm["Churn Risk"]
    ==
    "Medium Risk"
]


active = filtered_rfm[
    filtered_rfm["Churn Risk"]
    ==
    "Active"
]


churn_rate = (

    len(high_risk)
    /
    total_customers
    *
    100

    if total_customers
    else 0

)



revenue_at_risk = (
    high_risk["Monetary"]
    .sum()
)



avg_customer_value = (
    filtered_rfm["Monetary"]
    .mean()
)



# --------------------------------------------------------
# KPI CARDS
# --------------------------------------------------------

row1 = st.columns(4)


row1[0].metric(
    "👥 Customers",
    f"{total_customers:,}"
)


row1[1].metric(
    "🔴 High Risk",
    f"{len(high_risk):,}"
)


row1[2].metric(
    "📉 Churn Rate",
    f"{churn_rate:.2f}%"
)


row1[3].metric(
    "💰 Revenue At Risk",
    f"${revenue_at_risk:,.0f}"
)



row2 = st.columns(3)


row2[0].metric(
    "🟢 Active Customers",
    f"{len(active):,}"
)


row2[1].metric(
    "🟡 Medium Risk",
    f"{len(medium_risk):,}"
)


row2[2].metric(
    "💎 Avg Customer Value",
    f"${avg_customer_value:,.2f}"
)



st.divider()

# --------------------------------------------------------
# LOAD CHURN MODEL
# --------------------------------------------------------

from pathlib import Path
import joblib


BASE_DIR = Path(__file__).resolve().parents[2]


model_path = BASE_DIR / "models" / "churn_model.pkl"


if model_path.exists():

    churn_model = joblib.load(model_path)

else:

    churn_model = None
    st.warning(
        f"Churn model not found: {model_path}"
    )
    
# --------------------------------------------------------
# AI CHURN PREDICTOR
# --------------------------------------------------------

st.subheader("🤖 AI Customer Churn Predictor")


if churn_model is not None:


    col1, col2, col3 = st.columns(3)


    with col1:

        input_recency = st.number_input(
            "⏳ Days Since Last Purchase",
            min_value=0,
            max_value=1000,
            value=90
        )


    with col2:

        input_frequency = st.number_input(
            "🛒 Total Orders",
            min_value=1,
            max_value=1000,
            value=5
        )


    with col3:

        input_monetary = st.number_input(
            "💰 Total Spending",
            min_value=0.0,
            value=500.0
        )



    # Generate RFM Scores

    input_r_score = max(
        1,
        min(
            5,
            int(5 - input_recency / 100)
        )
    )


    input_f_score = max(
        1,
        min(
            5,
            int(input_frequency / 5)
        )
    )


    input_m_score = max(
        1,
        min(
            5,
            int(input_monetary / 500)
        )
    )



    prediction_input = pd.DataFrame(

        [[
            input_recency,
            input_frequency,
            input_monetary,
            input_r_score,
            input_f_score,
            input_m_score
        ]],

        columns=[

            "Recency",
            "Frequency",
            "Monetary",
            "R_Score",
            "F_Score",
            "M_Score"

        ]

    )



    if st.button(
        "🔮 Predict Churn",
        use_container_width=True
    ):


        prediction = churn_model.predict(
            prediction_input
        )


        probability = churn_model.predict_proba(
            prediction_input
        )[0][1]



        st.divider()


        result_col1, result_col2 = st.columns(2)



        with result_col1:


            if prediction[0] == 1:

                st.error(
                    f"""
                    🔴 HIGH CHURN RISK

                    Churn Probability:

                    ## {probability:.2%}

                    """

                )

            else:

                st.success(
                    f"""
                    🟢 CUSTOMER IS SAFE

                    Churn Probability:

                    ## {probability:.2%}

                    """
                )



        with result_col2:


            gauge = go.Figure(

                go.Indicator(

                    mode="gauge+number",

                    value=probability*100,

                    title={
                        "text":
                        "Churn Probability (%)"
                    },

                    gauge={

                        "axis":{
                            "range":[0,100]
                        }

                    }

                )

            )


            gauge.update_layout(

                height=300,

                template="plotly_dark"

            )


            st.plotly_chart(

                gauge,

                use_container_width=True

            )



else:


    st.warning(
        "⚠️ Churn model not found. Train model and save churn_model.pkl"
    )



st.divider()



# --------------------------------------------------------
# CHURN RISK DISTRIBUTION
# --------------------------------------------------------

st.subheader(
    "📊 Customer Risk Distribution"
)



risk_data = (

    filtered_rfm["Churn Risk"]

    .value_counts()

    .reset_index()

)



risk_data.columns = [

    "Risk",

    "Customers"

]



left, right = st.columns(2)



with left:


    fig = px.pie(

        risk_data,

        names="Risk",

        values="Customers",

        hole=0.6,

        template="plotly_dark",

        title="🥧 Churn Segment Share"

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


    fig = px.bar(

        risk_data,

        x="Risk",

        y="Customers",

        color="Customers",

        template="plotly_dark",

        color_continuous_scale="Turbo",

        title="👥 Customers by Risk Level"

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
# RECENCY ANALYSIS
# --------------------------------------------------------

st.subheader(
    "⏳ Customer Activity Analysis"
)



fig = px.histogram(

    filtered_rfm,

    x="Recency",

    color="Churn Risk",

    nbins=40,

    template="plotly_dark",

    title="Customer Inactivity Distribution"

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
# CUSTOMER VALUE VS CHURN
# --------------------------------------------------------

st.subheader(
    "💎 Customer Value vs Churn Risk"
)


fig = px.scatter(

    filtered_rfm,

    x="Recency",

    y="Monetary",

    size="Frequency",

    color="Churn Risk",

    hover_data=[
        "Customer ID",
        "Frequency",
        "Monetary"
    ],

    template="plotly_dark",

    title="Customer Behavior Map"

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
# REVENUE AT RISK ANALYSIS
# --------------------------------------------------------

st.subheader(
    "💰 Revenue Loss Risk Analysis"
)



risk_revenue = (

    filtered_rfm

    .groupby("Churn Risk")

    ["Monetary"]

    .sum()

    .reset_index()

)



fig = px.bar(

    risk_revenue,

    x="Churn Risk",

    y="Monetary",

    color="Monetary",

    template="plotly_dark",

    color_continuous_scale="Viridis",

    title="Revenue Distribution by Customer Risk"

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
# COUNTRY WISE CHURN REVENUE
# --------------------------------------------------------

st.subheader(
    "🌍 Countries With Highest Churn Impact"
)



customer_country = (

    df[[

        "Customer ID",

        "Country"

    ]]

    .drop_duplicates()

)



country_churn = (

    filtered_rfm

    .merge(

        customer_country,

        on="Customer ID",

        how="left"

    )

)



country_churn = (

    country_churn[

        country_churn["Churn Risk"]

        ==
        "High Risk"

    ]

    .groupby("Country")

    ["Monetary"]

    .sum()

    .sort_values(
        ascending=False
    )

    .head(10)

    .reset_index()

)



fig = px.bar(

    country_churn,

    x="Country",

    y="Monetary",

    color="Monetary",

    template="plotly_dark",

    color_continuous_scale="Turbo",

    title="🔴 Revenue At Risk By Country"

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
# CUSTOMER RETENTION CENTER
# --------------------------------------------------------

st.subheader(
    "🚨 Customer Retention Center"
)



high_risk_customers = (

    filtered_rfm[

        filtered_rfm["Churn Risk"]

        ==
        "High Risk"

    ]

    .sort_values(

        "Monetary",

        ascending=False

    )

    .head(20)

)



def recommendation(row):


    if row["Monetary"] > 5000:

        return "⭐ VIP Retention Offer"


    elif row["Recency"] > 180:

        return "📩 Reactivation Campaign"


    else:

        return "🎁 Loyalty Discount"



high_risk_customers["Recommended Action"] = (

    high_risk_customers.apply(

        recommendation,

        axis=1

    )

)



st.dataframe(

    high_risk_customers[

        [

            "Customer ID",

            "Recency",

            "Frequency",

            "Monetary",

            "Churn Risk",

            "Recommended Action"

        ]

    ],

    use_container_width=True,

    height=400

)



st.divider()



# --------------------------------------------------------
# FEATURE IMPORTANCE
# --------------------------------------------------------

st.subheader(
    "🧠 AI Model Feature Importance"
)



if churn_model is not None:


    importance = pd.DataFrame(

        {

        "Feature":

        [

        "Recency",

        "Frequency",

        "Monetary",

        "R_Score",

        "F_Score",

        "M_Score"

        ],


        "Importance":

        churn_model.feature_importances_

        }

    ).sort_values(

        "Importance",

        ascending=False

    )



    fig = px.bar(

        importance,

        x="Importance",

        y="Feature",

        orientation="h",

        color="Importance",

        template="plotly_dark",

        title="Which Features Drive Churn?"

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
# BUSINESS INSIGHTS
# --------------------------------------------------------

st.subheader(
    "💡 AI Business Recommendations"
)



col1, col2 = st.columns(2)



with col1:


    st.success(

f"""

### Customer Overview

👥 Customers Analyzed:
**{total_customers:,}**


🔴 High Risk:
**{len(high_risk):,}**


📉 Churn Rate:
**{churn_rate:.2f}%**


💰 Revenue At Risk:
**${revenue_at_risk:,.0f}**

"""

    )



with col2:


    st.info(

"""

### Recommended Actions


✅ Target inactive customers

✅ Launch personalized discounts

✅ Reward loyal customers

✅ Contact high-value customers first

✅ Monitor churn probability regularly


"""

    )



st.divider()



st.caption(
    "© NeuralRetail AI | AI Customer Churn Prediction Dashboard"
)
