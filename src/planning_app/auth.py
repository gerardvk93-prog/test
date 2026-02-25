from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta


class AuthenticationError(ValueError):
    pass


@dataclass(frozen=True)
class AuthUser:
    id: int
    naam: str
    rol: str


def hash_password(password: str, salt: bytes | None = None) -> str:
    if not password:
        raise AuthenticationError("Wachtwoord mag niet leeg zijn.")
    salt_bytes = salt if salt is not None else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, 120_000)
    return f"{salt_bytes.hex()}:{digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split(":", 1)
        recomputed = hash_password(password, bytes.fromhex(salt_hex)).split(":", 1)[1]
        return hmac.compare_digest(recomputed, digest_hex)
    except ValueError:
        return False


def create_session(conn: sqlite3.Connection, user_id: int, ttl_hours: int = 12) -> str:
    token = secrets.token_urlsafe(32)
    expires_at = (datetime.utcnow() + timedelta(hours=ttl_hours)).isoformat()
    conn.execute(
        "INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
        (token, user_id, expires_at),
    )
    conn.commit()
    return token


def authenticate(conn: sqlite3.Connection, email: str, password: str) -> tuple[AuthUser, str]:
    row = conn.execute(
        "SELECT id, naam, rol, wachtwoord_hash FROM users WHERE email = ? AND actief = 1",
        (email,),
    ).fetchone()
    if row is None or not verify_password(password, row["wachtwoord_hash"]):
        raise AuthenticationError("Ongeldige inloggegevens.")

    user = AuthUser(id=row["id"], naam=row["naam"], rol=row["rol"])
    token = create_session(conn, user.id)
    return user, token


def actor_from_token(conn: sqlite3.Connection, token: str) -> AuthUser:
    row = conn.execute(
        """
        SELECT u.id, u.naam, u.rol, s.expires_at
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.token = ? AND u.actief = 1
        """,
        (token,),
    ).fetchone()
    if row is None:
        raise AuthenticationError("Ongeldige sessie.")

    expires_at = datetime.fromisoformat(row["expires_at"])
    if expires_at < datetime.utcnow():
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        raise AuthenticationError("Sessie verlopen.")

    return AuthUser(id=row["id"], naam=row["naam"], rol=row["rol"])
