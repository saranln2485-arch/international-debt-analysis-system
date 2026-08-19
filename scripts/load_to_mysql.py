"""
Stage 4 of the pipeline: Data Storage (SQL).

Creates the MySQL schema (database/01_schema.sql + 02_views.sql) and loads
the cleaned CSV (data/processed/international_debt_clean.csv) into the
normalized countries / indicators / debt_records tables.

Safe to re-run: 01_schema.sql drops and recreates all tables first, so
running this script twice just reloads the same data (no duplicate rows).

Usage:
    python scripts/load_to_mysql.py

Requires a MySQL server reachable with the credentials in .env — copy
.env.example to .env and fill it in first. See README.md for setup.
"""
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from app.db import get_connection, DATABASE_NAME  # noqa: E402

DATABASE_DIR = BASE_DIR / "database"
CLEAN_PATH = BASE_DIR / "data" / "processed" / "international_debt_clean.csv"


def run_sql_file(conn, filename):
    sql = (DATABASE_DIR / filename).read_text(encoding="utf-8")
    for result in conn.cmd_query_iter(sql):
        pass
    print(f"  ran {filename}")


def load_countries(conn, df):
    countries = (
        df[["country_code", "country_name", "entity_type"]]
        .drop_duplicates(subset=["country_code"])
        .sort_values("country_name")
    )
    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO countries (country_code, country_name, entity_type) VALUES (%s, %s, %s)",
        list(countries.itertuples(index=False, name=None)),
    )
    conn.commit()
    cur.execute("SELECT country_id, country_code FROM countries")
    code_to_id = {code: cid for cid, code in cur.fetchall()}
    cur.close()
    print(f"  loaded {len(countries)} countries")
    return code_to_id


def load_indicators(conn, df):
    indicators = (
        df[["indicator_code", "indicator_name"]]
        .drop_duplicates(subset=["indicator_code"])
        .sort_values("indicator_name")
    )
    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO indicators (indicator_code, indicator_name) VALUES (%s, %s)",
        list(indicators.itertuples(index=False, name=None)),
    )
    conn.commit()
    cur.execute("SELECT indicator_id, indicator_code FROM indicators")
    code_to_id = {code: iid for iid, code in cur.fetchall()}
    cur.close()
    print(f"  loaded {len(indicators)} indicators")
    return code_to_id


def load_debt_records(conn, df, country_ids, indicator_ids):
    rows = [
        (country_ids[r.country_code], indicator_ids[r.indicator_code], float(r.debt))
        for r in df.itertuples(index=False)
    ]
    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO debt_records (country_id, indicator_id, debt) VALUES (%s, %s, %s)",
        rows,
    )
    conn.commit()
    cur.close()
    print(f"  loaded {len(rows)} debt records")
    return len(rows)


def main():
    if not CLEAN_PATH.exists():
        print(f"Cleaned dataset not found at {CLEAN_PATH}. Run scripts/clean_data.py first.")
        sys.exit(1)

    df = pd.read_csv(CLEAN_PATH)
    print(f"Loaded cleaned dataset: {len(df)} rows")

    print("Connecting to MySQL...")
    conn = get_connection(with_database=False)
    try:
        print("Creating schema...")
        run_sql_file(conn, "01_schema.sql")
        # 01_schema.sql already USEs the database, but cmd_query_iter runs
        # each statement independently — reselect the db on this connection.
        conn.database = DATABASE_NAME

        print("Loading dimension tables...")
        country_ids = load_countries(conn, df)
        indicator_ids = load_indicators(conn, df)

        print("Loading fact table...")
        n_loaded = load_debt_records(conn, df, country_ids, indicator_ids)

        print("Creating views...")
        run_sql_file(conn, "02_views.sql")

        assert n_loaded == len(df), "Row count mismatch after load!"
        print(f"\nDatabase '{DATABASE_NAME}' ready: "
              f"{len(country_ids)} countries, {len(indicator_ids)} indicators, {n_loaded} debt records.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
