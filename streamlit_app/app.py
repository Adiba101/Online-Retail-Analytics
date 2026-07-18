import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="NeuralRetail AI",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------
# LOAD CSS
# ------------------------

css = Path(__file__).parent / "style.css"

if css.exists():
    st.markdown(
        f"<style>{css.read_text()}</style>",
        unsafe_allow_html=True
    )

# ------------------------
# HIDE STREAMLIT
# ------------------------

st.markdown("""
<style>

#MainMenu{
visibility:hidden;
}

footer{
visibility:hidden;
}

header{
visibility:hidden;
}

div[data-testid="stToolbar"]{
display:none;
}

</style>
""", unsafe_allow_html=True)

# ------------------------
# SIDEBAR
# ------------------------

st.sidebar.markdown("# 🛒 NeuralRetail AI")

st.sidebar.markdown("### AI Powered Retail Analytics")

st.sidebar.divider()

st.sidebar.success("Select any dashboard from below.")

st.markdown("""
<div style='padding-top:60px'></div>
""", unsafe_allow_html=True)

st.title("🛒 NeuralRetail AI")

st.subheader("Welcome!")

st.info("Select a dashboard from the left sidebar.")