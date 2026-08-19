"""MySQL connection helper, shared by scripts/load_to_mysql.py and the
Streamlit app. Reads credentials from .env (see .env.example)."""
import os
from contextlib import contextmanager
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

MYSQL_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "localhost"),
    "port": int(os.environ.get("MYSQL_PORT", "3306")),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", ""),
}
DATABASE_NAME = os.environ.get("MYSQL_DATABASE", "international_debt_db")


def get_connection(with_database=True):
    config = dict(MYSQL_CONFIG)
    if with_database:
        config["database"] = DATABASE_NAME
    return mysql.connector.connect(**config)


def is_configured() -> bool:
    """True if enough is set in .env to attempt a MySQL connection."""
    return bool(os.environ.get("MYSQL_USER"))


@contextmanager
def cursor(commit=False, dictionary=True):
    """Yields a cursor; commits on success, rolls back and re-raises on error."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=dictionary)
        yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def run_query(sql, params=None):
    """Run a SELECT and return a list of dict rows. Used by app/queries.py."""
    with cursor() as cur:
        cur.execute(sql, params or ())
        return cur.fetchall()
