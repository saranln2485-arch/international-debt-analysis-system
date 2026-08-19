"""
Stage 2 of the pipeline: Data Cleaning & Preprocessing.

Reads the raw CSV (data/raw/international_debt_raw.csv), cleans it, and
writes a structured, analysis-ready CSV (data/processed/international_debt_clean.csv).

Cleaning steps (each one logged with before/after counts so the report
is auditable, not just "trust me it's clean"):
    1. Standardize column names & strip whitespace on all text columns
    2. Normalize country_name casing (title case) so "AFGHANISTAN",
       "afghanistan" and "Afghanistan" collapse to one canonical value
    3. Coerce `debt` to numeric — handles blanks, "N/A"/"NA"/"-" placeholders,
       and thousand-separator strings ("72,894,453.70")
    4. Handle missing values: rows with unrecoverable/missing debt are
       dropped (can't analyze a debt figure that doesn't exist), but the
       count is reported rather than silently discarded
    5. Remove exact duplicate rows
    6. Drop invalid rows (negative debt, blank identifiers)
    7. Enforce final dtypes and column order

Usage:
    python scripts/clean_data.py
"""
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "raw" / "international_debt_raw.csv"
CLEAN_PATH = BASE_DIR / "data" / "processed" / "international_debt_clean.csv"

REQUIRED_COLUMNS = ["country_name", "country_code", "indicator_name", "indicator_code", "debt"]

# The World Bank IDS export mixes real sovereign countries with regional /
# income-group roll-ups (e.g. "South Asia", "IDA only") under the same
# country_name column. They're legitimate data, but including them in a
# "top countries by debt" ranking is misleading — a region isn't a country.
# We tag them rather than drop them, so downstream consumers (SQL, EDA,
# dashboard) can choose to include or exclude aggregates explicitly.
AGGREGATE_KEYWORDS = [
    "ida ", "ida&", "ibrd", "income", "developed countries", "world",
    "hipc", "fragile", "east asia", "europe & central asia", "euro area",
    "latin america", "middle east", "sub-saharan africa", "south asia",
    "arab world", "small states", "east asia & pacific", "pacific island",
    "heavily indebted", "least developed", "euro area", "classification",
]


def is_aggregate(country_name: str) -> bool:
    lower = country_name.lower()
    return any(kw in lower for kw in AGGREGATE_KEYWORDS)


def coerce_debt(value):
    """Turn any of the messy debt representations into a float, or NaN."""
    if pd.isna(value):
        return float("nan")
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if text in ("", "N/A", "NA", "-", "null", "None"):
        return float("nan")
    text = text.replace(",", "").replace("$", "")
    try:
        return float(text)
    except ValueError:
        return float("nan")


def main():
    report = {}

    df = pd.read_csv(RAW_PATH, dtype={"debt": "object"})
    report["rows_loaded"] = len(df)
    print(f"Loaded raw file: {len(df)} rows, columns={list(df.columns)}")

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Raw CSV is missing expected columns: {missing_cols}")

    # 1. Standardize column names & strip whitespace on text columns
    df.columns = [c.strip().lower() for c in df.columns]
    text_cols = ["country_name", "country_code", "indicator_name", "indicator_code"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # 2. Normalize casing on country_name
    df["country_name"] = df["country_name"].str.title()
    df["country_code"] = df["country_code"].str.upper()
    df["indicator_code"] = df["indicator_code"].str.upper()

    # 3. Coerce debt to numeric
    df["debt"] = df["debt"].apply(coerce_debt)

    # 4. Handle missing values
    before = len(df)
    missing_mask = df["debt"].isna() | (df[text_cols] == "").any(axis=1) | df[text_cols].isna().any(axis=1)
    report["rows_missing_dropped"] = int(missing_mask.sum())
    df = df.loc[~missing_mask].copy()
    print(f"  dropped {report['rows_missing_dropped']} rows with missing/unrecoverable values "
          f"({before} -> {len(df)})")

    # 5. Remove exact duplicate rows
    before = len(df)
    df = df.drop_duplicates(subset=text_cols + ["debt"], keep="first")
    report["duplicates_dropped"] = before - len(df)
    print(f"  dropped {report['duplicates_dropped']} exact duplicate rows ({before} -> {len(df)})")

    # 6. Drop invalid rows (negative debt is not economically meaningful here)
    before = len(df)
    df = df.loc[df["debt"] >= 0].copy()
    report["negative_debt_dropped"] = before - len(df)
    if report["negative_debt_dropped"]:
        print(f"  dropped {report['negative_debt_dropped']} rows with negative debt values")

    # 7. Final dtypes & column order
    df["debt"] = df["debt"].astype(float)

    # 8. Tag regional/income-group aggregates vs. real countries (see
    # AGGREGATE_KEYWORDS above) so downstream analysis can filter them out
    # of country-level rankings without losing the underlying data.
    df["entity_type"] = df["country_name"].apply(lambda n: "Aggregate" if is_aggregate(n) else "Country")
    df = df[REQUIRED_COLUMNS + ["entity_type"]].reset_index(drop=True)

    report["rows_final"] = len(df)
    report["distinct_countries"] = df["country_name"].nunique()
    report["distinct_indicators"] = df["indicator_name"].nunique()
    report["aggregate_entities"] = sorted(df.loc[df["entity_type"] == "Aggregate", "country_name"].unique().tolist())

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)

    print("\n--- Cleaning report ---")
    for k, v in report.items():
        print(f"  {k}: {v}")
    print(f"\nWrote cleaned file: {CLEAN_PATH}")
    return report


if __name__ == "__main__":
    main()
