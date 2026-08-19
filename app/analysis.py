"""
Pandas implementations of all 30 SQL analytical questions, operating
directly on the cleaned CSV (data/processed/international_debt_clean.csv).

Why this exists alongside database/03_queries.sql: the dashboard should
work in "Demo Mode" even before a MySQL server is configured, and the two
implementations (SQL vs. pandas) act as a cross-check on each other —
they're expected to return the same numbers, just computed differently.

Each function takes the cleaned DataFrame and returns a result DataFrame,
keyed by the same question numbers used in database/03_queries.sql.
"""
import pandas as pd


def _countries(df):
    return df[df["entity_type"] == "Country"]


def _country_totals(df):
    return (
        _countries(df)
        .groupby("country_name", as_index=False)["debt"]
        .sum()
        .rename(columns={"debt": "total_debt"})
        .sort_values("total_debt", ascending=False)
        .reset_index(drop=True)
    )


def _indicator_totals(df):
    return (
        df.groupby("indicator_name", as_index=False)["debt"]
        .sum()
        .rename(columns={"debt": "total_debt"})
        .sort_values("total_debt", ascending=False)
        .reset_index(drop=True)
    )


# --- Basic ------------------------------------------------------------

def q01(df):
    return pd.DataFrame({"country_name": sorted(_countries(df)["country_name"].unique())})


def q02(df):
    return pd.DataFrame({"total_countries": [_countries(df)["country_name"].nunique()]})


def q03(df):
    return pd.DataFrame({"total_indicators": [df["indicator_name"].nunique()]})


def q04(df):
    return df[["country_name", "indicator_name", "debt"]].head(10).reset_index(drop=True)


def q05(df):
    return pd.DataFrame({"total_global_debt": [df["debt"].sum()]})


def q06(df):
    return pd.DataFrame({"indicator_name": sorted(df["indicator_name"].unique())})


def q07(df):
    return (
        df.groupby("country_name", as_index=False)
        .size()
        .rename(columns={"size": "record_count"})
        .sort_values("record_count", ascending=False)
        .reset_index(drop=True)
    )


def q08(df):
    out = df[df["debt"] > 1_000_000_000][["country_name", "indicator_name", "debt"]]
    return out.sort_values("debt", ascending=False).reset_index(drop=True)


def q09(df):
    return pd.DataFrame({
        "min_debt": [df["debt"].min()],
        "max_debt": [df["debt"].max()],
        "avg_debt": [df["debt"].mean()],
    })


def q10(df):
    return pd.DataFrame({"total_records": [len(df)]})


# --- Intermediate -------------------------------------------------------

def q11(df):
    return _country_totals(df)


def q12(df):
    return _country_totals(df).head(10)


def q13(df):
    return (
        _countries(df)
        .groupby("country_name", as_index=False)["debt"]
        .mean()
        .rename(columns={"debt": "avg_debt"})
        .sort_values("avg_debt", ascending=False)
        .reset_index(drop=True)
    )


def q14(df):
    return _indicator_totals(df)


def q15(df):
    return _indicator_totals(df).head(1)


def q16(df):
    return _country_totals(df).tail(1).reset_index(drop=True)


def q17(df):
    return (
        df.groupby(["country_name", "indicator_name"], as_index=False)["debt"]
        .sum()
        .rename(columns={"debt": "total_debt"})
        .sort_values("total_debt", ascending=False)
        .reset_index(drop=True)
    )


def q18(df):
    return (
        df.groupby("country_name", as_index=False)["indicator_name"]
        .nunique()
        .rename(columns={"indicator_name": "indicator_count"})
        .sort_values("indicator_count", ascending=False)
        .reset_index(drop=True)
    )


def q19(df):
    totals = _country_totals(df)
    return totals[totals["total_debt"] > totals["total_debt"].mean()].reset_index(drop=True)


def q20(df):
    totals = _country_totals(df).copy()
    totals["debt_rank"] = totals["total_debt"].rank(method="min", ascending=False).astype(int)
    return totals


# --- Advanced -------------------------------------------------------

def q21(df):
    return _indicator_totals(df).head(5)


def q22(df):
    totals = _country_totals(df).copy()
    grand_total = df["debt"].sum()
    totals["pct_of_global_debt"] = (totals["total_debt"] / grand_total * 100).round(2)
    return totals


def q23(df):
    countries = _countries(df).copy()
    countries["rn"] = countries.groupby("indicator_name")["debt"].rank(method="first", ascending=False)
    top3 = countries[countries["rn"] <= 3].sort_values(["indicator_name", "rn"])
    return top3[["indicator_name", "country_name", "debt"]].reset_index(drop=True)


def q24(df):
    grp = _countries(df).groupby("country_name")["debt"]
    out = grp.agg(max_debt="max", min_debt="min").reset_index()
    out["debt_range"] = out["max_debt"] - out["min_debt"]
    return out.sort_values("debt_range", ascending=False).reset_index(drop=True)


def q25(df):
    return _country_totals(df).head(10)  # vw_top10_countries_by_debt equivalent


def q26(df):
    totals = _country_totals(df).copy()
    totals["qtile"] = pd.qcut(totals["total_debt"].rank(method="first"), 4, labels=[1, 2, 3, 4])
    totals["debt_category"] = totals["qtile"].map({4: "High Debt", 1: "Low Debt", 2: "Medium Debt", 3: "Medium Debt"})
    return totals[["country_name", "total_debt", "debt_category"]]


def q27(df):
    totals = _country_totals(df).copy()
    totals["cumulative_debt"] = totals["total_debt"].cumsum()
    return totals


def q28(df):
    ind_avg = (
        df.groupby("indicator_name", as_index=False)["debt"]
        .mean()
        .rename(columns={"debt": "avg_debt"})
    )
    overall_avg = df["debt"].mean()
    return ind_avg[ind_avg["avg_debt"] > overall_avg].sort_values("avg_debt", ascending=False).reset_index(drop=True)


def q29(df):
    totals = _country_totals(df).copy()
    grand_total = df["debt"].sum()
    totals["pct_of_global_debt"] = totals["total_debt"] / grand_total * 100
    out = totals[totals["pct_of_global_debt"] > 5].copy()
    out["pct_of_global_debt"] = out["pct_of_global_debt"].round(2)
    return out.reset_index(drop=True)


def q30(df):
    countries = _countries(df).copy()
    countries["rn"] = countries.groupby("country_name")["debt"].rank(method="first", ascending=False)
    dominant = countries[countries["rn"] == 1].sort_values("debt", ascending=False)
    return dominant.rename(columns={"indicator_name": "dominant_indicator"})[
        ["country_name", "dominant_indicator", "debt"]
    ].reset_index(drop=True)


QUERY_FUNCTIONS = {
    1: q01, 2: q02, 3: q03, 4: q04, 5: q05, 6: q06, 7: q07, 8: q08, 9: q09, 10: q10,
    11: q11, 12: q12, 13: q13, 14: q14, 15: q15, 16: q16, 17: q17, 18: q18, 19: q19, 20: q20,
    21: q21, 22: q22, 23: q23, 24: q24, 25: q25, 26: q26, 27: q27, 28: q28, 29: q29, 30: q30,
}


def run(query_id: int, df: pd.DataFrame) -> pd.DataFrame:
    return QUERY_FUNCTIONS[query_id](df)
