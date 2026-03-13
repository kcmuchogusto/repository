"""PropPredict AU - Streamlit UI.

Run with: streamlit run ui/app.py
"""

import streamlit as st

st.set_page_config(
    page_title="PropPredict AU",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Navigation ──────────────────────────────────────────────────────────
PAGES = {
    "Site Analysis": "analyze",
    "Strategy Comparison": "compare",
    "Area Scanner": "scan",
    "Data Sources": "datasources",
}

st.sidebar.title("PropPredict AU")
st.sidebar.caption("Australian Property Development Opportunity Predictor")
st.sidebar.divider()
page = st.sidebar.radio("Navigation", list(PAGES.keys()), label_visibility="collapsed")

# ── Page routing ────────────────────────────────────────────────────────
if page == "Site Analysis":
    from ui.pages import analyze_page
    analyze_page.render()
elif page == "Strategy Comparison":
    from ui.pages import compare_page
    compare_page.render()
elif page == "Area Scanner":
    from ui.pages import scan_page
    scan_page.render()
elif page == "Data Sources":
    from ui.pages import datasources_page
    datasources_page.render()
