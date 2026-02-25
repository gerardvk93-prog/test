#!/usr/bin/env python3
"""Production entrypoint: initialize DB and start API server."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from src.planning_app.api import run_server
from src.planning_app.database import initialize_schema


def _seed_demo_if_needed(db_file: Path) -> None:
    if os.getenv("SEED_DEMO_DATA", "false").lower() != "true":
        return

    from scripts_seed_demo import main as seed_main

    # Ensure seed script writes to same db path.
    os.environ["PLANNING_APP_DB_PATH"] = str(db_file)
    seed_main()


def main() -> None:
    db_path = Path(os.getenv("PLANNING_APP_DB_PATH", "planning_app.db"))
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))

    with sqlite3.connect(db_path) as conn:
        initialize_schema(conn)

    _seed_demo_if_needed(db_path)
    run_server(db_path=str(db_path), host=host, port=port)


if __name__ == "__main__":
    main()
