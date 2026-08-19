"""
Loads the 30 analytical questions + their SQL straight out of
database/03_queries.sql (single source of truth — no copy-pasted SQL
strings to drift out of sync), and runs them either against a live MySQL
database or, if one isn't configured/reachable, against the cleaned CSV
via app/analysis.py's pandas equivalents ("Demo Mode").
"""
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

from app import analysis, db

BASE_DIR = Path(__file__).resolve().parent.parent
QUERIES_SQL_PATH = BASE_DIR / "database" / "03_queries.sql"
CLEAN_CSV_PATH = BASE_DIR / "data" / "processed" / "international_debt_clean.csv"

SECTION_MARKERS = [
    ("BASIC QUERIES", "Basic"),
    ("INTERMEDIATE LEVEL", "Intermediate"),
    ("ADVANCED LEVEL", "Advanced"),
]


def _section_for(qid: int) -> str:
    if qid <= 10:
        return "Basic"
    if qid <= 20:
        return "Intermediate"
    return "Advanced"


@lru_cache(maxsize=1)
def load_questions():
    """Parse database/03_queries.sql into [{id, question, sql, section}, ...]."""
    text = QUERIES_SQL_PATH.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*\n", text)
    questions = []
    for block in blocks:
        stripped = block.strip()
        m = re.match(r"--\s*(\d+)\.\s*(.+)", stripped)
        if not m:
            continue
        qid = int(m.group(1))
        question_text = m.group(2).strip()
        sql_lines = [
            line for line in stripped.splitlines()
            if not re.match(r"--\s*\d+\.", line) and not line.strip().startswith("-- (")
        ]
        sql = "\n".join(sql_lines).strip()
        questions.append({
            "id": qid,
            "question": question_text,
            "sql": sql,
            "section": _section_for(qid),
        })
    return sorted(questions, key=lambda q: q["id"])


@lru_cache(maxsize=1)
def _clean_df():
    return pd.read_csv(CLEAN_CSV_PATH)


def mysql_available() -> bool:
    if not db.is_configured():
        return False
    try:
        conn = db.get_connection()
        conn.close()
        return True
    except Exception:
        return False


def run_question(query_id: int):
    """Returns (DataFrame, source_label) where source_label is 'MySQL' or 'CSV (Demo Mode)'."""
    if mysql_available():
        sql = next(q["sql"] for q in load_questions() if q["id"] == query_id)
        try:
            with db.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()
            return pd.DataFrame(rows), "MySQL"
        except Exception:
            pass  # fall through to CSV fallback below
    return analysis.run(query_id, _clean_df()), "CSV (Demo Mode)"
