# International Debt Analysis System

End-to-end data analytics pipeline over the World Bank's International Debt
Statistics dataset: CSV → cleaning → EDA → normalized MySQL database → 30 SQL
analytical queries → interactive Streamlit dashboard (Plotly/Seaborn/Matplotlib),
with a Power BI path documented as an alternative front end.

See [`PROJECT_DOCUMENTATION.md`](PROJECT_DOCUMENTATION.md) for the full
architecture, ERD, and how each project requirement is satisfied.

## Quickstart

```bash
pip install -r requirements.txt

# 1. Build the raw ("as received") and cleaned datasets
python scripts/simulate_raw_messiness.py
python scripts/clean_data.py

# 2. Exploratory Data Analysis — charts + docs/EDA_REPORT.md
python scripts/eda.py

# 3. (Optional but recommended) Load into MySQL
cp .env.example .env   # fill in your MySQL credentials — needs MySQL 8.0+
python scripts/load_to_mysql.py

# 4. Launch the dashboard
streamlit run app.py
```

**The dashboard works even without step 3.** If `.env` isn't configured or
MySQL isn't reachable, `app.py` automatically falls back to running the same
30 queries as pandas equivalents against the cleaned CSV ("Demo Mode") — you
get a fully working dashboard immediately, and the live-database path is
ready the moment you point it at a real MySQL server.

## A note on the raw data

The authentic World Bank export
(`data/raw/international_debt_original.csv`, 2,357 rows, 124 countries, 25
indicators) is already clean — no nulls, no duplicates. To make the
"handle missing values / duplicates / inconsistent formatting" part of the
brief demonstrate real work, `scripts/simulate_raw_messiness.py` derives
`data/raw/international_debt_raw.csv` from it by deliberately, reproducibly
reintroducing the kinds of issues a raw export commonly has (missing debt
values, "N/A" placeholders, comma-formatted numbers, inconsistent
casing/whitespace, duplicate rows). Nothing about the underlying debt
figures is changed — only formatting/completeness noise on top of real
values. `scripts/clean_data.py` is what undoes it, with a printed
before/after report. Full details in the script's docstring.

## A data quirk worth knowing

The World Bank export mixes real sovereign countries with regional /
income-group roll-ups under the same `country_name` column (e.g. "South
Asia", "IDA only", "Least developed countries: UN classification").
`clean_data.py` tags each row `entity_type = 'Country'` or `'Aggregate'`,
and every country-ranking query/chart in this project filters to real
countries only — see `docs/EDA_REPORT.md` section 1 for the exact list
found in this dataset.

## Project layout

```
data/raw/            authentic source CSV + simulated messy "as received" CSV
data/processed/      cleaned, analysis-ready CSV
scripts/
  simulate_raw_messiness.py   builds the messy raw CSV (see note above)
  clean_data.py               Stage 2: cleaning & preprocessing
  eda.py                      Stage 3: EDA — charts + docs/EDA_REPORT.md
  load_to_mysql.py            Stage 4: creates schema + loads MySQL
database/
  01_schema.sql       normalized schema (countries, indicators, debt_records)
  02_views.sql        vw_top10_countries_by_debt, vw_country_debt_category, etc.
  03_queries.sql      all 30 analytical queries, Basic/Intermediate/Advanced
app/
  db.py               MySQL connection helper (reads .env)
  analysis.py         pandas equivalents of all 30 queries (CSV fallback)
  queries.py          runs a query against MySQL, falls back to analysis.py
  ui/                 one module per Streamlit page
app.py                Streamlit entry point
docs/
  EDA_REPORT.md       generated insights report + charts (docs/images/)
  POWER_BI_GUIDE.md   connecting Power BI to the same MySQL database
PROJECT_DOCUMENTATION.md   architecture, ERD, requirement-by-requirement mapping
```

## Requirements

- Python 3.10+
- MySQL 8.0+ if you want the live-database path (the SQL uses CTEs and
  window functions, which MySQL only supports from 8.0 onward)
