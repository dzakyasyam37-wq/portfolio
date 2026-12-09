import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "Portofolio.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema_sql)
    print(f"[OKK] DATABASE berhasil disiapkan di: {DB_PATH}")

if __name__ == "__main__":
    init_db()