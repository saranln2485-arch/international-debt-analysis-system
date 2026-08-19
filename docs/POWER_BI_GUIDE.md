# Connecting Power BI to This Project

The Streamlit app (`app.py`) is the primary, ready-to-run dashboard for this
project. This guide is for the "or Power BI" deliverable — connecting Power
BI Desktop to the same MySQL database so the same insights can be rebuilt
as native Power BI visuals.

## 1. Prerequisites

- Power BI Desktop (Windows) installed.
- The **MySQL Connector/NET** driver installed — Power BI's MySQL connector
  needs this to talk to MySQL. Download from
  [dev.mysql.com/downloads/connector/net](https://dev.mysql.com/downloads/connector/net/).
- The database populated: `python scripts/load_to_mysql.py` has been run
  successfully against a reachable MySQL 8.0+ server.

## 2. Connect

1. Open Power BI Desktop → **Get Data** → search **MySQL database**.
2. Server: `<MYSQL_HOST>:<MYSQL_PORT>` (from your `.env`, e.g. `localhost:3306`).
3. Database: `international_debt_db`.
4. Choose **Import** mode (the dataset is small — a few thousand rows —
   so Import is simpler and faster than DirectQuery for this project).
5. In the Navigator, select these tables/views and click **Load**:
   - `countries`
   - `indicators`
   - `debt_records`
   - `vw_country_totals`
   - `vw_indicator_totals`
   - `vw_top10_countries_by_debt`
   - `vw_country_debt_category`

## 3. Model relationships

Power BI should auto-detect these from the foreign keys, but verify in
**Model view**:

- `debt_records[country_id]` → `countries[country_id]` (many-to-one)
- `debt_records[indicator_id]` → `indicators[indicator_id]` (many-to-one)

This mirrors the star schema in `database/01_schema.sql`: two dimension
tables (`countries`, `indicators`) around the `debt_records` fact table.

## 4. Suggested measures (DAX)

```
Total Global Debt = SUM(debt_records[debt])

Total Debt (Selected) =
CALCULATE(
    SUM(debt_records[debt]),
    countries[entity_type] = "Country"
)

Pct of Global Debt =
DIVIDE([Total Debt (Selected)], [Total Global Debt], 0) * 100
```

Filter `countries[entity_type] = "Country"` on any visual ranking
countries — the database also carries a few regional/income-group
roll-ups (e.g. "South Asia") that shouldn't be ranked alongside real
countries (see `scripts/clean_data.py` for why).

## 5. Suggested visuals (mirrors the Streamlit pages)

| Streamlit page | Power BI visual |
|---|---|
| Overview KPI cards | Card visuals: Total Global Debt, Country Count, Indicator Count |
| Top 10 Countries bar chart | Horizontal bar chart on `vw_top10_countries_by_debt` |
| Top 5 Indicators bar chart | Horizontal bar chart on `vw_indicator_totals`, Top N filter = 5 |
| Debt Category pie chart | Donut chart on `vw_country_debt_category`, legend = `debt_category` |
| Country Analysis page | Page with a Country slicer + bar chart of `debt_records` filtered to the slicer, sliced by `indicator_name` |
| Indicator Analysis page | Page with an Indicator slicer + bar chart of top countries for that indicator |
| SQL Explorer | Not applicable in Power BI — use the Streamlit app, or run `database/03_queries.sql` directly in a MySQL client |

## 6. Publishing (optional)

If you have a Power BI Pro/Premium license, **Publish** to the Power BI
Service and set up a **scheduled refresh** against the MySQL database (via
an on-premises data gateway if MySQL isn't publicly reachable) to keep the
report current as new World Bank data is loaded.
