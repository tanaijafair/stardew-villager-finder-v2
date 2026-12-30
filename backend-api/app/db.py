import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "villager.db"


def get_connection(db_path=DB_PATH):
    """Open a connection to the villager database."""
    if not Path(db_path).exists():
        raise FileNotFoundError(f"{db_path} not found. Run data/seed.py first.")

    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    """Allow routes to access the database."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
