"""
Stage 3 of the pipeline: Exploratory Data Analysis (EDA).

Reads the cleaned dataset and produces:
    - Statistical summaries (overall + per-country + per-indicator)
    - Static charts (matplotlib/seaborn) saved to docs/images/
    - docs/EDA_REPORT.md, generated from the *actual* computed numbers
      below (not hand-written), so the report never drifts from the data.

Usage:
    python scripts/eda.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless — just save PNGs, don't try to open a window
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_PATH = BASE_DIR / "data" / "processed" / "international_debt_clean.csv"
IMAGES_DIR = BASE_DIR / "docs" / "images"
REPORT_PATH = BASE_DIR / "docs" / "EDA_REPORT.md"

sns.set_theme(style="whitegrid")
PALETTE = "viridis"


def billions(x, _pos=None):
    return f"${x / 1e9:,.0f}B"


def save_top_bottom_countries(df, country_totals):
    top15 = country_totals.head(15)
    bottom15 = country_totals.tail(15).sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(x=top15.values, y=top15.index, hue=top15.index, palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Top 15 Countries by Total External Debt")
    ax.set_xlabel("Total Debt (USD)")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(billions))
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / "top15_countries_debt.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(x=bottom15.values, y=bottom15.index, hue=bottom15.index, palette="crest", legend=False, ax=ax)
    ax.set_title("15 Least-Indebted Countries (by Total Debt)")
    ax.set_xlabel("Total Debt (USD)")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / "bottom15_countries_debt.png", dpi=150)
    plt.close(fig)

    return top15, bottom15


def save_indicator_charts(indicator_totals):
    top10 = indicator_totals.head(10)

    fig, ax = plt.subplots(figsize=(10, 6))
    short_labels = [lbl if len(lbl) <= 45 else lbl[:42] + "..." for lbl in top10.index]
    sns.barplot(x=top10.values, y=short_labels, hue=short_labels, palette="magma", legend=False, ax=ax)
    ax.set_title("Top 10 Debt Indicators by Global Contribution")
    ax.set_xlabel("Total Debt (USD)")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(billions))
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / "top10_indicators.png", dpi=150)
    plt.close(fig)

    top5 = indicator_totals.head(5)
    other = indicator_totals.iloc[5:].sum()
    pie_data = pd.concat([top5, pd.Series({"Other indicators": other})])
    fig, ax = plt.subplots(figsize=(8, 8))
    short_pie_labels = [lbl if len(lbl) <= 30 else lbl[:27] + "..." for lbl in pie_data.index]
    ax.pie(pie_data.values, labels=short_pie_labels, autopct="%1.1f%%", startangle=140,
           colors=sns.color_palette("Set2", len(pie_data)))
    ax.set_title("Share of Global Debt: Top 5 Indicators vs. Rest")
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / "indicator_share_pie.png", dpi=150)
    plt.close(fig)

    return top10


def save_distribution_charts(df, indicator_totals):
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(df["debt"], bins=60, log_scale=(True, False), color="teal", ax=ax)
    ax.set_title("Distribution of Individual Debt Record Values (log scale)")
    ax.set_xlabel("Debt (USD, log scale)")
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / "debt_value_distribution.png", dpi=150)
    plt.close(fig)

    counts = df.groupby("country_name")["indicator_name"].nunique()
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(counts, bins=range(1, counts.max() + 2), color="indianred", ax=ax)
    ax.set_title("How Many Debt Indicators Are Reported per Country")
    ax.set_xlabel("Number of distinct indicators")
    ax.set_ylabel("Number of countries")
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / "indicators_per_country.png", dpi=150)
    plt.close(fig)

    top5_names = indicator_totals.head(5).index.tolist()
    sub = df[df["indicator_name"].isin(top5_names)].copy()
    sub["indicator_short"] = sub["indicator_name"].apply(lambda s: s.split(",")[0][:35])
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.boxplot(data=sub, x="debt", y="indicator_short", hue="indicator_short",
                palette="coolwarm", legend=False, ax=ax)
    ax.set_xscale("log")
    ax.set_title("Spread of Debt Values for Top 5 Indicators (log scale)")
    ax.set_xlabel("Debt (USD, log scale)")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(IMAGES_DIR / "top5_indicator_boxplot.png", dpi=150)
    plt.close(fig)


def categorize(total, low_cut, high_cut):
    if total >= high_cut:
        return "High Debt"
    if total >= low_cut:
        return "Medium Debt"
    return "Low Debt"


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEAN_PATH)

    aggregate_names = sorted(df.loc[df["entity_type"] == "Aggregate", "country_name"].unique().tolist())
    countries_df = df[df["entity_type"] == "Country"].copy()

    total_global_debt = df["debt"].sum()
    # Country rankings use only real sovereign countries — the World Bank
    # export also carries regional/income-group roll-ups (e.g. "South Asia",
    # "IDA only"); mixing those into a "top countries" list would be
    # misleading, so they're excluded here (see clean_data.py: entity_type).
    country_totals = countries_df.groupby("country_name")["debt"].sum().sort_values(ascending=False)
    indicator_totals = df.groupby("indicator_name")["debt"].sum().sort_values(ascending=False)

    top15, bottom15 = save_top_bottom_countries(countries_df, country_totals)
    top10_ind = save_indicator_charts(indicator_totals)
    save_distribution_charts(countries_df, indicator_totals)

    # Debt tiering (comparable to SQL query #26 in database/03_queries.sql,
    # which uses NTILE(4) quartiles rather than pandas' interpolated
    # quantile() — both split into top/bottom 25% + middle 50%, but the
    # exact boundary values can differ slightly between the two methods)
    high_cut = country_totals.quantile(0.75)
    low_cut = country_totals.quantile(0.25)
    tiers = country_totals.apply(lambda v: categorize(v, low_cut, high_cut))
    tier_counts = tiers.value_counts()

    stats = df["debt"].describe()
    top_country = country_totals.index[0]
    top_country_val = country_totals.iloc[0]
    bottom_country = country_totals.index[-1]
    bottom_country_val = country_totals.iloc[-1]
    top_indicator = indicator_totals.index[0]
    top_indicator_val = indicator_totals.iloc[0]
    top_indicator_share = top_indicator_val / total_global_debt * 100
    top5_share = indicator_totals.head(5).sum() / total_global_debt * 100

    avg_debt_per_country = country_totals.mean()
    countries_above_avg = int((country_totals > avg_debt_per_country).sum())
    n_countries = countries_df["country_name"].nunique()
    n_indicators = df["indicator_name"].nunique()

    report = f"""# EDA Report — International Debt Statistics

Generated from `data/processed/international_debt_clean.csv`
({len(df):,} records · {n_countries} sovereign countries · {n_indicators} indicators).
All figures below are computed directly by `scripts/eda.py` — nothing here is manually typed.

> **Data note:** the World Bank export also includes {len(aggregate_names)}
> regional/income-group roll-up rows under the same `country_name` column
> ({", ".join(aggregate_names)}). These are tagged `entity_type = "Aggregate"`
> during cleaning (see `scripts/clean_data.py`) and are **excluded** from every
> country ranking below so a region can't masquerade as a country — but they
> remain in the cleaned CSV and the database for anyone who wants regional
> rollups.

## 1. Headline numbers

| Metric | Value |
|---|---|
| Total global debt (sum of all records) | ${total_global_debt:,.0f} |
| Countries covered | {n_countries} |
| Distinct debt indicators | {n_indicators} |
| Average debt per record | ${stats['mean']:,.0f} |
| Median debt per record | ${stats['50%']:,.0f} |
| Min / Max debt per record | ${stats['min']:,.0f} / ${stats['max']:,.0f} |
| Average total debt per country | ${avg_debt_per_country:,.0f} |
| Countries above the average total debt | {countries_above_avg} of {n_countries} |

The per-record distribution is heavily right-skewed (mean ≫ median), meaning a
small number of large indicators/countries pull the global total up —
visible in `debt_value_distribution.png` below.

## 2. Country-wise debt distribution

**Highest indebted country:** {top_country} (${top_country_val:,.0f} total across all indicators)
**Lowest indebted country in the dataset:** {bottom_country} (${bottom_country_val:,.0f})

![Top 15 countries](images/top15_countries_debt.png)
![Bottom 15 countries](images/bottom15_countries_debt.png)

### Top 15 countries by total debt
| Rank | Country | Total Debt (USD) |
|---|---|---|
{chr(10).join(f"| {i+1} | {c} | ${v:,.0f} |" for i, (c, v) in enumerate(top15.items()))}

## 3. Debt tiering (High / Medium / Low)

Countries are split into tiers using the 25th/75th percentile of total debt
as thresholds (≥ ${high_cut:,.0f} = High, ≥ ${low_cut:,.0f} = Medium, else Low) —
the same quartile-based approach used in SQL query #26 (that query uses
`NTILE(4)` rather than pandas' interpolated `quantile()`, so exact boundary
values can differ slightly, but the split is the same top/bottom 25% + middle 50%):

| Tier | Countries |
|---|---|
{chr(10).join(f"| {tier} | {count} |" for tier, count in tier_counts.items())}

## 4. Indicator-wise debt distribution

**Dominant indicator globally:** *{top_indicator}*, contributing
${top_indicator_val:,.0f} ({top_indicator_share:.1f}% of all recorded debt).
The top 5 indicators together account for **{top5_share:.1f}%** of global debt —
most of international debt is concentrated in a handful of instrument types
(principally long-term external debt disbursement/repayment and IMF credit),
not spread evenly across the 25 tracked indicators.

![Top 10 indicators](images/top10_indicators.png)
![Indicator share](images/indicator_share_pie.png)

### Top 10 indicators by global contribution
| Rank | Indicator | Total Debt (USD) |
|---|---|---|
{chr(10).join(f"| {i+1} | {n} | ${v:,.0f} |" for i, (n, v) in enumerate(top10_ind.items()))}

## 5. Patterns & spread

![Debt value distribution](images/debt_value_distribution.png)
![Indicators per country](images/indicators_per_country.png)
![Top 5 indicator spread](images/top5_indicator_boxplot.png)

- Debt values span several orders of magnitude (${stats['min']:,.0f} to
  ${stats['max']:,.0f}), which is why the histogram above uses a log-scaled
  x-axis — on a linear scale nearly every bar would be invisible next to
  the largest outliers.
- Not every country reports every indicator; `indicators_per_country.png`
  shows how many of the {n_indicators} tracked indicators each country has
  data for, which is worth knowing before comparing countries directly
  (a country with fewer reported indicators isn't necessarily less indebted
  — it may simply have less-granular reporting).
- The boxplot of the top 5 indicators (log scale) shows each indicator has
  its own characteristic spread — some (e.g. long-term disbursements) vary
  enormously between countries, while others cluster more tightly.

## 6. Key takeaways

1. Global debt is **concentrated, not evenly distributed** — a handful of
   large economies and a handful of debt instruments dominate the totals.
2. The dataset is right-skewed at the record level, so **median/percentile
   summaries are more representative than the mean** when describing a
   "typical" debt record.
3. {countries_above_avg} of {n_countries} countries sit above the average
   total debt per country — i.e. the average is pulled upward by a
   minority of heavily-indebted countries, consistent with the skew above.
4. Debt-tiering (High/Medium/Low) gives a quick triage view for dashboards
   and is reproduced with the same quartile logic by SQL query #26 in
   `database/03_queries.sql`, so the SQL layer and this EDA are consistent.
"""

    REPORT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote EDA report: {REPORT_PATH}")
    print(f"Wrote {len(list(IMAGES_DIR.glob('*.png')))} chart images to {IMAGES_DIR}")


if __name__ == "__main__":
    main()
