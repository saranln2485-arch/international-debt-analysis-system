# EDA Report — International Debt Statistics

Generated from `data/processed/international_debt_clean.csv`
(2,310 records · 121 sovereign countries · 25 indicators).
All figures below are computed directly by `scripts/eda.py` — nothing here is manually typed.

> **Data note:** the World Bank export also includes 3
> regional/income-group roll-up rows under the same `country_name` column
> (Ida Only, Least Developed Countries: Un Classification, South Asia). These are tagged `entity_type = "Aggregate"`
> during cleaning (see `scripts/clean_data.py`) and are **excluded** from every
> country ranking below so a region can't masquerade as a country — but they
> remain in the cleaned CSV and the database for anyone who wants regional
> rollups.

## 1. Headline numbers

| Metric | Value |
|---|---|
| Total global debt (sum of all records) | $2,999,230,512,605 |
| Countries covered | 121 |
| Distinct debt indicators | 25 |
| Average debt per record | $1,298,368,187 |
| Median debt per record | $106,108,148 |
| Min / Max debt per record | $0 / $96,218,620,836 |
| Average total debt per country | $19,505,121,043 |
| Countries above the average total debt | 24 of 121 |

The per-record distribution is heavily right-skewed (mean ≫ median), meaning a
small number of large indicators/countries pull the global total up —
visible in `debt_value_distribution.png` below.

## 2. Country-wise debt distribution

**Highest indebted country:** China ($284,996,950,567 total across all indicators)
**Lowest indebted country in the dataset:** Sao Tome And Principe ($44,798,032)

![Top 15 countries](images/top15_countries_debt.png)
![Bottom 15 countries](images/bottom15_countries_debt.png)

### Top 15 countries by total debt
| Rank | Country | Total Debt (USD) |
|---|---|---|
| 1 | China | $284,996,950,567 |
| 2 | Brazil | $280,623,966,141 |
| 3 | Russian Federation | $191,289,057,259 |
| 4 | Turkey | $151,125,758,035 |
| 5 | India | $133,627,060,958 |
| 6 | Mexico | $124,596,786,217 |
| 7 | Indonesia | $113,435,696,694 |
| 8 | Angola | $71,368,842,500 |
| 9 | Cameroon | $68,527,390,311 |
| 10 | Egypt, Arab Rep. | $62,077,727,757 |
| 11 | Colombia | $45,430,117,605 |
| 12 | Pakistan | $45,139,315,398 |
| 13 | Kazakhstan | $43,753,348,882 |
| 14 | Vietnam | $43,342,509,143 |
| 15 | Romania | $42,813,979,498 |

## 3. Debt tiering (High / Medium / Low)

Countries are split into tiers using the 25th/75th percentile of total debt
as thresholds (≥ $14,223,413,458 = High, ≥ $627,922,922 = Medium, else Low) —
the same quartile-based approach used in SQL query #26 (that query uses
`NTILE(4)` rather than pandas' interpolated `quantile()`, so exact boundary
values can differ slightly, but the split is the same top/bottom 25% + middle 50%):

| Tier | Countries |
|---|---|
| Medium Debt | 60 |
| High Debt | 31 |
| Low Debt | 30 |

## 4. Indicator-wise debt distribution

**Dominant indicator globally:** *Principal repayments on external debt, long-term (AMT, current US$)*, contributing
$731,427,725,805 (24.4% of all recorded debt).
The top 5 indicators together account for **59.2%** of global debt —
most of international debt is concentrated in a handful of instrument types
(principally long-term external debt disbursement/repayment and IMF credit),
not spread evenly across the 25 tracked indicators.

![Top 10 indicators](images/top10_indicators.png)
![Indicator share](images/indicator_share_pie.png)

### Top 10 indicators by global contribution
| Rank | Indicator | Total Debt (USD) |
|---|---|---|
| 1 | Principal repayments on external debt, long-term (AMT, current US$) | $731,427,725,805 |
| 2 | Principal repayments on external debt, private nonguaranteed (PNG) (AMT, current US$) | $374,029,479,147 |
| 3 | Disbursements on external debt, long-term (DIS, current US$) | $250,426,335,020 |
| 4 | PPG, official creditors (DIS, current US$) | $220,879,958,687 |
| 5 | Interest payments on external debt, long-term (INT, current US$) | $199,606,698,872 |
| 6 | PPG, private creditors (AMT, current US$) | $176,761,343,242 |
| 7 | PPG, official creditors (AMT, current US$) | $144,534,261,658 |
| 8 | PPG, bilateral (DIS, current US$) | $137,380,491,662 |
| 9 | PPG, multilateral (DIS, current US$) | $99,814,220,315 |
| 10 | Interest payments on external debt, private nonguaranteed (PNG) (INT, current US$) | $96,128,903,709 |

## 5. Patterns & spread

![Debt value distribution](images/debt_value_distribution.png)
![Indicators per country](images/indicators_per_country.png)
![Top 5 indicator spread](images/top5_indicator_boxplot.png)

- Debt values span several orders of magnitude ($0 to
  $96,218,620,836), which is why the histogram above uses a log-scaled
  x-axis — on a linear scale nearly every bar would be invisible next to
  the largest outliers.
- Not every country reports every indicator; `indicators_per_country.png`
  shows how many of the 25 tracked indicators each country has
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
3. 24 of 121 countries sit above the average
   total debt per country — i.e. the average is pulled upward by a
   minority of heavily-indebted countries, consistent with the skew above.
4. Debt-tiering (High/Medium/Low) gives a quick triage view for dashboards
   and is reproduced with the same quartile logic by SQL query #26 in
   `database/03_queries.sql`, so the SQL layer and this EDA are consistent.
