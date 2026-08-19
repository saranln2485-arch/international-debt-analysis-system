import plotly.express as px
import streamlit as st

from app import queries


def render():
    st.header("Global Debt Overview")

    kpi_df, _ = queries.run_question(5)
    total_global_debt = kpi_df.iloc[0, 0]
    countries_df, _ = queries.run_question(2)
    total_countries = int(countries_df.iloc[0, 0])
    indicators_df, _ = queries.run_question(3)
    total_indicators = int(indicators_df.iloc[0, 0])
    stats_df, _ = queries.run_question(9)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Global Debt", f"${total_global_debt / 1e9:,.1f}B")
    col2.metric("Countries Tracked", total_countries)
    col3.metric("Debt Indicators", total_indicators)

    col1, col2, col3 = st.columns(3)
    col1.metric("Min Debt Record", f"${stats_df.iloc[0]['min_debt']:,.0f}")
    col2.metric("Max Debt Record", f"${stats_df.iloc[0]['max_debt']:,.0f}")
    col3.metric("Avg Debt Record", f"${stats_df.iloc[0]['avg_debt']:,.0f}")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 10 Countries by Total Debt")
        top10, source = queries.run_question(12)
        fig = px.bar(
            top10, x="total_debt", y="country_name", orientation="h",
            labels={"total_debt": "Total Debt (USD)", "country_name": ""},
            color="total_debt", color_continuous_scale="viridis",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Source: {source}")

    with col2:
        st.subheader("Top 5 Indicators by Global Contribution")
        top5, source = queries.run_question(21)
        top5 = top5.copy()
        top5["indicator_short"] = top5["indicator_name"].apply(lambda s: s.split(",")[0][:40])
        fig = px.bar(
            top5, x="total_debt", y="indicator_short", orientation="h",
            labels={"total_debt": "Total Debt (USD)", "indicator_short": ""},
            color="total_debt", color_continuous_scale="magma",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Source: {source}")

    st.divider()
    st.subheader("Debt Category Distribution (High / Medium / Low)")
    tiers, source = queries.run_question(26)
    tier_counts = tiers["debt_category"].value_counts().reset_index()
    tier_counts.columns = ["debt_category", "count"]
    fig = px.pie(
        tier_counts, names="debt_category", values="count", hole=0.4,
        color="debt_category",
        color_discrete_map={"High Debt": "#8b0000", "Medium Debt": "#d99b00", "Low Debt": "#2e7d32"},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"Source: {source}")
