from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable


DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "planning_app.db"
SCHEMA_PATH = Path(__file__).resolve().parents[2] / "db" / "schema.sql"


def connect(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_schema(conn: sqlite3.Connection, schema_sql: str | None = None) -> None:
    sql = schema_sql if schema_sql is not None else SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(sql)
    conn.commit()


def fetch_one_value(conn: sqlite3.Connection, query: str, params: Iterable[object] = ()) -> object | None:
    row = conn.execute(query, tuple(params)).fetchone()
    if row is None:
        return None
    return row[0]
