import plotly.express as px
import streamlit as st

from app import queries


def render():
    st.header("Country-Wise Debt Analysis")

    all_totals, source = queries.run_question(11)
    country_list = sorted(all_totals["country_name"].unique())
    selected = st.selectbox("Select a country", country_list, index=country_list.index("India") if "India" in country_list else 0)

    row = all_totals[all_totals["country_name"] == selected].iloc[0]
    rank_df, _ = queries.run_question(20)
    rank = int(rank_df[rank_df["country_name"] == selected]["debt_rank"].iloc[0])
    pct_df, _ = queries.run_question(22)
    pct = pct_df[pct_df["country_name"] == selected]["pct_of_global_debt"].iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Debt", f"${row['total_debt']:,.0f}")
    col2.metric("Global Rank", f"#{rank} of {len(country_list)}")
    col3.metric("Share of Global Debt", f"{pct:.2f}%")

    st.divider()
    st.subheader(f"Debt Breakdown by Indicator — {selected}")
    detail_all, _ = queries.run_question(17)
    detail = detail_all[detail_all["country_name"] == selected].sort_values("total_debt", ascending=False)
    detail = detail.copy()
    detail["indicator_short"] = detail["indicator_name"].apply(lambda s: s.split(",")[0][:45])

    fig = px.bar(
        detail, x="total_debt", y="indicator_short", orientation="h",
        labels={"total_debt": "Debt (USD)", "indicator_short": ""},
        color="total_debt", color_continuous_scale="teal",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, height=max(400, 28 * len(detail)),
                       coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Show raw data"):
        st.dataframe(detail[["indicator_name", "total_debt"]].reset_index(drop=True), use_container_width=True)

    st.divider()
    st.subheader("Compare Countries")
    compare = st.multiselect("Pick countries to compare", country_list, default=[selected])
    if compare:
        cmp_df = all_totals[all_totals["country_name"].isin(compare)].sort_values("total_debt", ascending=False)
        fig2 = px.bar(cmp_df, x="country_name", y="total_debt",
                      labels={"total_debt": "Total Debt (USD)", "country_name": ""},
                      color="country_name")
        st.plotly_chart(fig2, use_container_width=True)

    st.caption(f"Source: {source}")
