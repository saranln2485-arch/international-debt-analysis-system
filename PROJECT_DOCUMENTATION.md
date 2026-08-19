# Project Documentation — International Debt Analysis System

## 1. Objective

Build a complete data-analytics pipeline over the World Bank's International
Debt Statistics dataset covering the full lifecycle: **collection → cleaning
→ EDA → SQL storage/modeling → visualization/dashboard → insights**, using
Python, MySQL, and Plotly/Seaborn/Matplotlib/Streamlit.

## 2. Dataset

**Source:** World Bank International Debt Statistics (the standard dataset
behind this class of "Analyze International Debt Statistics" project).
124 countries/entities, 25 debt indicators, 2,357 authentic records —
`data/raw/international_debt_original.csv`.

Columns: `country_name`, `country_code`, `indicator_name`, `indicator_code`,
`debt` (USD).

See [README.md](README.md#a-note-on-the-raw-data) for how the "raw, messy
CSV" used as the pipeline's actual input (`international_debt_raw.csv`) was
derived from this authentic export, and why.

## 3. Pipeline architecture

```mermaid
flowchart LR
    A[World Bank CSV export] --> B[simulate_raw_messiness.py]
    B --> C[(data/raw/\ninternational_debt_raw.csv)]
    C --> D[clean_data.py\nStage 2: Cleaning]
    D --> E[(data/processed/\ninternational_debt_clean.csv)]
    E --> F[eda.py\nStage 3: EDA]
    F --> G[docs/EDA_REPORT.md\n+ docs/images/*.png]
    E --> H[load_to_mysql.py\nStage 4: SQL Storage]
    H --> I[(MySQL:\ncountries / indicators /\ndebt_records)]
    I --> J[database/03_queries.sql\n30 analytical queries]
    I --> K[app.py — Streamlit\nStage 5: Visualization]
    E -.CSV fallback if no DB.-> K
    J --> K
```

## 4. Database design (ERD)

Normalized (3NF), star-schema style: two dimension tables and one fact
table, joined on integer surrogate keys.

```mermaid
erDiagram
    countries ||--o{ debt_records : "has"
    indicators ||--o{ debt_records : "has"

    countries {
        int country_id PK
        varchar country_code UK
        varchar country_name
        enum entity_type "Country | Aggregate"
    }
    indicators {
        int indicator_id PK
        varchar indicator_code UK
        varchar indicator_name
    }
    debt_records {
        int debt_id PK
        int country_id FK
        int indicator_id FK
        decimal debt
    }
```

`debt_records` carries a `UNIQUE(country_id, indicator_id)` constraint (one
debt figure per country/indicator pair) plus a `CHECK (debt >= 0)`. See
[database/01_schema.sql](database/01_schema.sql).

## 5. Pipeline stages in detail

| Stage | Script | What it does |
|---|---|---|
| 1. Data Collection | `scripts/simulate_raw_messiness.py` | Authentic World Bank CSV → realistic "as received" raw CSV |
| 2. Cleaning & Preprocessing | `scripts/clean_data.py` | Missing-value handling, duplicate removal, type coercion, text standardization, aggregate tagging |
| 3. EDA | `scripts/eda.py` | Country/indicator distributions, top/bottom rankings, tiering, statistical summaries, 7 charts |
| 4. SQL Storage & Modeling | `database/01_schema.sql`, `02_views.sql`, `scripts/load_to_mysql.py` | Normalized schema, views, Python→MySQL load |
| 5. Analysis | `database/03_queries.sql` | 30 analytical queries, Basic/Intermediate/Advanced |
| 6. Visualization | `app.py` + `app/ui/*.py` | 5-page Streamlit dashboard (Plotly), MySQL-backed with CSV fallback |
| Alt. Visualization | `docs/POWER_BI_GUIDE.md` | Rebuilding the same visuals in Power BI against MySQL |

## 6. Key data-quality finding

The World Bank export mixes real sovereign countries with regional /
income-group roll-ups (e.g. *South Asia*, *IDA only*, *Least developed
countries: UN classification*) under the same `country_name` column. Left
unhandled, this would put a *region* at #3 in a "top countries by debt"
ranking. `clean_data.py` tags every row `entity_type = 'Country'` or
`'Aggregate'`; every country-level ranking in the SQL, the EDA, and the
dashboard filters to `'Country'` only, while the aggregates remain in the
database for anyone who wants regional rollups. Full detail in
`docs/EDA_REPORT.md`.

## 7. Headline insights

(Computed by `scripts/eda.py` directly from the data — see
[docs/EDA_REPORT.md](docs/EDA_REPORT.md) for the complete report and charts.)

- **Total global debt across all records:** ~$3.0 trillion.
- **121 real countries, 25 indicators, 2,310 cleaned records.**
- **Most indebted country:** China, followed closely by Brazil, then Russia,
  Turkey, and India round out the top 5.
- **Dominant indicator:** *Principal repayments on external debt, long-term*
  accounts for ~24% of all recorded debt on its own; the top 5 indicators
  together account for ~59% — debt is concentrated in a handful of
  instrument types, not spread evenly across all 25.
- **Distribution is heavily right-skewed:** the mean per-record debt
  ($1.3B) is roughly 12x the median ($106M), so a small number of large
  economies/indicators dominate global totals — most individual debt
  records are far smaller than the average suggests.
- Debt tiering (quartile-based High/Medium/Low) splits countries roughly
  31 High / 60 Medium / 30 Low.

## 8. Requirement-to-deliverable mapping

| Brief requirement | Where it's satisfied |
|---|---|
| CSV → DataFrame conversion | `scripts/clean_data.py`, `scripts/eda.py` (pandas) |
| Handle missing values & duplicates | `scripts/clean_data.py` steps 4–5, logged report |
| Data preprocessing & transformation | `scripts/clean_data.py` steps 1–3, 6–8 |
| EDA | `scripts/eda.py` → `docs/EDA_REPORT.md` |
| Country-wise debt analysis | `app/ui/country_analysis.py`, SQL queries 7,11–13,16,18–20,22,24,29 |
| MySQL & SQL queries | `database/*.sql`, `scripts/load_to_mysql.py` |
| Data modeling & relationships (PK/FK) | `database/01_schema.sql` (see ERD above) |
| 30 SQL analytical queries | `database/03_queries.sql` |
| Data visualization (Plotly/Seaborn/Matplotlib) | `scripts/eda.py` (Matplotlib/Seaborn static charts), `app/ui/*.py` (Plotly interactive) |
| Dashboard (Streamlit / Power BI) | `app.py` (Streamlit, live), `docs/POWER_BI_GUIDE.md` (Power BI path) |
| End-to-end pipeline | Section 3 diagram above |

## 9. Running the project

See [README.md](README.md#quickstart).

## 10. Known limitations

- MySQL 8.0+ is required (CTEs + window functions used throughout
  `database/03_queries.sql`); MySQL 5.7 will not run these queries as-is.
- The dashboard's "Demo Mode" (CSV fallback) and the MySQL path are
  expected to return matching numbers since they implement the same logic
  in pandas vs. SQL — `app/analysis.py` vs. `database/03_queries.sql` — but
  query 26's tiering uses different quantile algorithms (pandas
  `quantile()` interpolation vs. SQL `NTILE()`), so a handful of
  boundary-case countries can land in a different tier between the two.
