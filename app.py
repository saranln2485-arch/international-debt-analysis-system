import streamlit as st

from app import queries
from app.ui import country_analysis, indicator_analysis, insights, overview, sql_explorer

st.set_page_config(page_title="International Debt Analysis System", layout="wide", page_icon="\U0001F4B0")

PAGES = {
    "Overview": overview,
    "Country Analysis": country_analysis,
    "Indicator Analysis": indicator_analysis,
    "SQL Explorer (30 Queries)": sql_explorer,
    "Insights & EDA Report": insights,
}

with st.sidebar:
    st.title("\U0001F4B0 Debt Analytics")
    st.caption("International Debt Analysis System")
    choice = st.radio("Navigate", list(PAGES.keys()))
    st.divider()
    if queries.mysql_available():
        st.success("Connected to MySQL")
    else:
        st.warning("Demo Mode — using cleaned CSV")
        st.caption("Copy `.env.example` to `.env` and set your MySQL credentials, "
                    "then run `python scripts/load_to_mysql.py` for live database mode.")

PAGES[choice].render()
