#!/usr/bin/env python3
"""Initialize a SQLite database for the MVP schema."""

import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
SCHEMA = ROOT / "db" / "schema.sql"
DB_FILE = ROOT / "planning_app.db"


def main() -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    print(f"Database initialized: {DB_FILE}")


if __name__ == "__main__":
    main()
