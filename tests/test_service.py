import unittest
from datetime import datetime
import sqlite3

from src.planning_app.database import initialize_schema
from src.planning_app.service import Actor, AuthorizationError, DomainError, PlanningAppService


class TestPlanningAppService(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        initialize_schema(self.conn)
        self.service = PlanningAppService(self.conn)

        self.conn.execute(
            "INSERT INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (1, 'Planner', 'planner@test.nl', 'planner', 'x')"
        )
        self.conn.execute(
            "INSERT INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (2, 'Admin', 'admin@test.nl', 'administratie', 'x')"
        )
        self.conn.execute(
            "INSERT INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (3, 'Jan', 'jan@test.nl', 'medewerker', 'x')"
        )
        self.conn.execute("INSERT INTO klanten (id, naam) VALUES (1, 'Klant A')")
        self.conn.execute("INSERT INTO projecten (id, klant_id, naam) VALUES (10, 1, 'Project A')")
        self.conn.execute(
            "INSERT INTO uren_registraties (id, medewerker_id, klant_id, project_id, datum, status) VALUES (100, 3, 1, 10, '2026-01-10', 'Concept')"
        )
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_medewerker_can_add_own_hour_rule(self):
        new_id = self.service.add_hour_rule(
            actor=Actor(user_id=3, role="medewerker"),
            urenregistratie_id=100,
            handeling="frezen",
            starttijd=datetime(2026, 1, 10, 13, 0),
            eindtijd=datetime(2026, 1, 10, 17, 0),
            pauze_minuten=30,
            op_zaak=False,
        )
        self.assertGreater(new_id, 0)

    def test_medewerker_cannot_add_for_other_user(self):
        self.conn.execute(
            "INSERT INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (4, 'Piet', 'piet@test.nl', 'medewerker', 'x')"
        )
        self.conn.commit()
        with self.assertRaises(AuthorizationError):
            self.service.add_hour_rule(
                actor=Actor(user_id=4, role="medewerker"),
                urenregistratie_id=100,
                handeling="frezen",
                starttijd=datetime(2026, 1, 10, 13, 0),
                eindtijd=datetime(2026, 1, 10, 17, 0),
                pauze_minuten=30,
                op_zaak=False,
            )

    def test_planner_can_offer_and_admin_can_handle(self):
        self.service.set_registration_status(Actor(1, "planner"), 100, "Aangeboden")
        self.service.set_registration_status(Actor(2, "administratie"), 100, "Afgehandeld")
        row = self.conn.execute("SELECT status FROM uren_registraties WHERE id = 100").fetchone()
        self.assertEqual(row["status"], "Afgehandeld")

    def test_admin_cannot_offer(self):
        with self.assertRaises(AuthorizationError):
            self.service.set_registration_status(Actor(2, "administratie"), 100, "Aangeboden")

    def test_invalid_transition_rejected(self):
        with self.assertRaises(DomainError):
            self.service.set_registration_status(Actor(1, "planner"), 100, "Afgehandeld")


if __name__ == "__main__":
    unittest.main()
