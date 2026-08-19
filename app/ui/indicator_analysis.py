import plotly.express as px
import streamlit as st

from app import queries


def render():
    st.header("Indicator-Wise Debt Analysis")

    all_totals, source = queries.run_question(14)
    indicator_list = sorted(all_totals["indicator_name"].unique())
    default_idx = 0
    selected = st.selectbox("Select a debt indicator", indicator_list, index=default_idx)

    row = all_totals[all_totals["indicator_name"] == selected].iloc[0]
    grand_total = all_totals["total_debt"].sum()
    share = row["total_debt"] / grand_total * 100

    col1, col2 = st.columns(2)
    col1.metric("Total Debt for this Indicator", f"${row['total_debt']:,.0f}")
    col2.metric("Share of Global Debt", f"{share:.2f}%")

    st.divider()
    st.subheader(f"Top Countries — {selected[:70]}")
    detail_all, _ = queries.run_question(17)
    detail = detail_all[detail_all["indicator_name"] == selected].sort_values("total_debt", ascending=False).head(15)

    fig = px.bar(
        detail, x="total_debt", y="country_name", orientation="h",
        labels={"total_debt": "Debt (USD)", "country_name": ""},
        color="total_debt", color_continuous_scale="sunset",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("All Indicators Ranked by Global Contribution")
    ranked = all_totals.copy()
    ranked["pct_of_global"] = (ranked["total_debt"] / grand_total * 100).round(2)
    st.dataframe(ranked.reset_index(drop=True), use_container_width=True)

    st.caption(f"Source: {source}")
