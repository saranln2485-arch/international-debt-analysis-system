"""
Simulate a realistic "as received from source system" raw file.

Why this exists
----------------
The authentic World Bank International Debt Statistics export
(data/raw/international_debt_original.csv) is already clean -- no nulls,
no duplicates, consistent formatting. That's great for trusting the
numbers, but it means the "handle missing values / duplicates / messy
formatting" part of the project has nothing real to chew on.

To make the Data Cleaning + EDA stages of the pipeline demonstrate real
work (and match the messy-CSV problem statement), this script takes the
authentic export and *deliberately* reintroduces the kinds of issues a
raw government/financial export commonly has:

  - missing debt values (blank cells)
  - missing values encoded as text ("N/A", "NA", "-")
  - exact duplicate rows
  - inconsistent whitespace / casing in country names
  - numbers formatted as strings with thousand separators ("72,894,453.70")
  - shuffled row order (raw exports are rarely pre-sorted)

Nothing about the underlying debt figures is changed or fabricated --
only formatting/completeness noise is added on top of real values, and
only to a small, seeded (reproducible) subset of rows. This is the file
referenced everywhere else in the project as "the raw CSV"; the
untouched original is kept alongside it for reference/audit.

Usage:
    python scripts/simulate_raw_messiness.py
"""
import random
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SRC = BASE_DIR / "data" / "raw" / "international_debt_original.csv"
DEST = BASE_DIR / "data" / "raw" / "international_debt_raw.csv"

SEED = 42


def main():
    random.seed(SEED)
    df = pd.read_csv(SRC, dtype={"debt": "object"})
    n = len(df)
    print(f"Loaded authentic source: {n} rows")

    # 1. Missing debt values: blank + text placeholders
    missing_idx = random.sample(range(n), k=max(1, int(n * 0.02)))
    placeholders = ["", "N/A", "NA", "-"]
    for i, idx in enumerate(missing_idx):
        df.loc[idx, "debt"] = placeholders[i % len(placeholders)]
    print(f"  injected {len(missing_idx)} missing/placeholder debt values")

    # 2. Numbers formatted as strings with thousands separators
    remaining = [i for i in range(n) if i not in set(missing_idx)]
    comma_idx = random.sample(remaining, k=max(1, int(n * 0.03)))
    for idx in comma_idx:
        val = float(df.loc[idx, "debt"])
        df.loc[idx, "debt"] = f"{val:,.2f}"
    print(f"  reformatted {len(comma_idx)} debt values with thousand separators")

    # 3. Inconsistent whitespace / casing on country_name
    case_idx = random.sample(range(n), k=max(1, int(n * 0.05)))
    for i, idx in enumerate(case_idx):
        name = df.loc[idx, "country_name"]
        variant = i % 3
        if variant == 0:
            df.loc[idx, "country_name"] = f"  {name}  "
        elif variant == 1:
            df.loc[idx, "country_name"] = name.upper()
        else:
            df.loc[idx, "country_name"] = name.lower()
    print(f"  scrambled whitespace/casing on {len(case_idx)} country_name values")

    # 4. Exact duplicate rows (append copies of random existing rows)
    dup_rows = df.sample(n=max(1, int(n * 0.01)), random_state=SEED)
    df = pd.concat([df, dup_rows], ignore_index=True)
    print(f"  appended {len(dup_rows)} exact duplicate rows")

    # 5. Shuffle row order like a real export dump
    df = df.sample(frac=1, random_state=SEED).reset_index(drop=True)

    DEST.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DEST, index=False)
    print(f"\nWrote raw (messy) file: {DEST} ({len(df)} rows)")


if __name__ == "__main__":
    main()
