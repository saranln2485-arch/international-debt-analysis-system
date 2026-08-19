import pandas as pd
import plotly.express as px
import streamlit as st

from app import queries


def _maybe_chart(df: pd.DataFrame):
    """Auto-chart simple (label, number) result shapes; otherwise just the table."""
    if df.shape[1] != 2 or len(df) < 2 or len(df) > 40:
        return
    label_col, value_col = df.columns[0], df.columns[1]
    if not pd.api.types.is_numeric_dtype(df[value_col]):
        return
    fig = px.bar(df, x=value_col, y=label_col, orientation="h",
                 color=value_col, color_continuous_scale="viridis")
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, coloraxis_showscale=False,
                       height=max(350, 24 * len(df)))
    st.plotly_chart(fig, use_container_width=True)


def render():
    st.header("SQL Explorer — All 30 Analytical Queries")
    st.caption(
        "Every query here runs live against MySQL when it's configured (see .env); "
        "otherwise it falls back to an equivalent pandas computation over the cleaned CSV "
        "('CSV (Demo Mode)') so the dashboard is still usable without a database."
    )

    all_questions = queries.load_questions()
    sections = ["Basic", "Intermediate", "Advanced"]
    tabs = st.tabs(sections)

    for tab, section in zip(tabs, sections):
        with tab:
            section_qs = [q for q in all_questions if q["section"] == section]
            labels = [f"{q['id']}. {q['question']}" for q in section_qs]
            choice = st.selectbox("Choose a question", labels, key=f"select_{section}")
            qid = int(choice.split(".")[0])
            question = next(q for q in section_qs if q["id"] == qid)

            with st.expander("View SQL"):
                st.code(question["sql"], language="sql")

            df, source = queries.run_question(qid)
            st.caption(f"Source: {source} · {len(df)} row(s)")
            st.dataframe(df, use_container_width=True)
            _maybe_chart(df)
