#!/usr/bin/env python3
"""Seed demo data for local API testing."""

import os
import sqlite3
from pathlib import Path

from src.planning_app.auth import hash_password

DB_FILE = Path(os.getenv("PLANNING_APP_DB_PATH", Path(__file__).parent / "planning_app.db"))


def upsert_user(conn: sqlite3.Connection, user_id: int, naam: str, email: str, rol: str, wachtwoord: str) -> None:
    conn.execute(
        """
        INSERT INTO users (id, naam, email, rol, wachtwoord_hash, actief)
        VALUES (?, ?, ?, ?, ?, 1)
        ON CONFLICT(id) DO UPDATE SET
          naam = excluded.naam,
          email = excluded.email,
          rol = excluded.rol,
          wachtwoord_hash = excluded.wachtwoord_hash,
          actief = 1
        """,
        (user_id, naam, email, rol, hash_password(wachtwoord)),
    )


def main() -> None:
    with sqlite3.connect(DB_FILE) as conn:
        upsert_user(conn, 1, "Planner", "planner@example.com", "planner", "welkom123")
        upsert_user(conn, 2, "Administratie", "administratie@example.com", "administratie", "welkom123")
        upsert_user(conn, 3, "Medewerker", "medewerker@example.com", "medewerker", "welkom123")
        conn.execute("INSERT OR IGNORE INTO klanten (id, naam) VALUES (1, 'Demo Klant')")
        conn.execute("INSERT OR IGNORE INTO projecten (id, klant_id, naam) VALUES (10, 1, 'Demo Project')")
        conn.execute(
            """
            INSERT OR IGNORE INTO uren_registraties
            (id, medewerker_id, klant_id, project_id, datum, status)
            VALUES (100, 3, 1, 10, '2026-01-10', 'Concept')
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO planning_items
            (id, medewerker_id, project_id, machine_id, starttijd, eindtijd, item_type, notitie)
            VALUES (200, 3, 10, NULL, '2026-01-10T13:00:00', '2026-01-10T17:00:00', 'werk', 'Frezen perceel 4')
            """
        )
    print("Demo data inserted/updated. Wachtwoord voor demo users: welkom123")


if __name__ == "__main__":
    main()
