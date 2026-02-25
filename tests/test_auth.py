import sqlite3
import unittest

from src.planning_app.auth import (
    AuthenticationError,
    actor_from_token,
    authenticate,
    hash_password,
    verify_password,
)
from src.planning_app.database import initialize_schema


class TestAuth(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        initialize_schema(self.conn)
        self.conn.execute(
            "INSERT INTO users (id, naam, email, rol, wachtwoord_hash) VALUES (?, ?, ?, ?, ?)",
            (1, "Planner", "planner@example.com", "planner", hash_password("welkom123")),
        )
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_hash_and_verify_password(self):
        hashed = hash_password("abc123")
        self.assertTrue(verify_password("abc123", hashed))
        self.assertFalse(verify_password("wrong", hashed))

    def test_authenticate_success(self):
        user, token = authenticate(self.conn, "planner@example.com", "welkom123")
        self.assertEqual(user.rol, "planner")
        self.assertTrue(token)

    def test_authenticate_fail(self):
        with self.assertRaises(AuthenticationError):
            authenticate(self.conn, "planner@example.com", "fout")

    def test_actor_from_token(self):
        _, token = authenticate(self.conn, "planner@example.com", "welkom123")
        user = actor_from_token(self.conn, token)
        self.assertEqual(user.id, 1)


if __name__ == "__main__":
    unittest.main()
