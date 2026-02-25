#!/usr/bin/env python3
"""Seed demo data for local API testing."""

import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).parent / "planning_app.db"


def main() -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (1, 'Planner', 'planner@example.com', 'planner', 'x')"
        )
        conn.execute(
            "INSERT OR IGNORE INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (2, 'Administratie', 'administratie@example.com', 'administratie', 'x')"
        )
        conn.execute(
            "INSERT OR IGNORE INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (3, 'Medewerker', 'medewerker@example.com', 'medewerker', 'x')"
        )
        conn.execute("INSERT OR IGNORE INTO klanten (id, naam) VALUES (1, 'Demo Klant')")
        conn.execute("INSERT OR IGNORE INTO projecten (id, klant_id, naam) VALUES (10, 1, 'Demo Project')")
        conn.execute(
            """
            INSERT OR IGNORE INTO uren_registraties
            (id, medewerker_id, klant_id, project_id, datum, status)
            VALUES (100, 3, 1, 10, '2026-01-10', 'Concept')
            """
        )
    print("Demo data inserted (if missing).")


if __name__ == "__main__":
    main()
