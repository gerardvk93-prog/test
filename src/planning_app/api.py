from __future__ import annotations

import json
from contextlib import closing
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .auth import AuthenticationError, actor_from_token, authenticate
from .database import connect
from .service import Actor, AuthorizationError, DomainError, PlanningAppService

WEB_DIR = Path(__file__).resolve().parents[2] / "web"


class ApiHandler(BaseHTTPRequestHandler):
    server_version = "PlanningAppAPI/1.0"

    def _json(self, code: int, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_body(self) -> dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length <= 0:
            return {}
        return json.loads(self.rfile.read(content_length).decode("utf-8"))

    def _auth_actor(self, conn) -> Actor:
        auth_header = self.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise AuthenticationError("Authorization header ontbreekt.")
        token = auth_header.split(" ", 1)[1].strip()
        user = actor_from_token(conn, token)
        return Actor(user_id=user.id, role=user.rol)

    def _serve_static(self, path: str) -> bool:
        rel_path = "index.html" if path in {"/", "/index.html"} else path.lstrip("/")
        file_path = WEB_DIR / rel_path
        if not file_path.exists() or not file_path.is_file():
            return False

        content_type = "text/plain; charset=utf-8"
        if file_path.suffix == ".html":
            content_type = "text/html; charset=utf-8"
        elif file_path.suffix == ".css":
            content_type = "text/css; charset=utf-8"
        elif file_path.suffix == ".js":
            content_type = "application/javascript; charset=utf-8"

        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        return True

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path

        if path in {"/", "/index.html", "/styles.css", "/app.js"} and self._serve_static(path):
            return

        if path == "/health":
            self._json(HTTPStatus.OK, {"status": "ok"})
            return

        if path == "/me":
            with closing(connect(Path(self.server.db_path))) as conn:
                try:
                    actor = self._auth_actor(conn)
                    row = conn.execute(
                        "SELECT id, naam, email, rol FROM users WHERE id = ?", (actor.user_id,)
                    ).fetchone()
                    self._json(HTTPStatus.OK, {"user": dict(row)})
                except AuthenticationError as exc:
                    self._json(HTTPStatus.UNAUTHORIZED, {"error": str(exc)})
            return

        if path in {"/planning-items", "/registrations"}:
            with closing(connect(Path(self.server.db_path))) as conn:
                try:
                    actor = self._auth_actor(conn)
                    if path == "/planning-items":
                        query = "SELECT id, medewerker_id, project_id, machine_id, starttijd, eindtijd, item_type, notitie FROM planning_items"
                    else:
                        query = "SELECT id, medewerker_id, klant_id, project_id, datum, status FROM uren_registraties"
                    params: list[Any] = []
                    if actor.role == "medewerker":
                        query += " WHERE medewerker_id = ?"
                        params.append(actor.user_id)
                    items = [dict(row) for row in conn.execute(query, params).fetchall()]
                    self._json(HTTPStatus.OK, {"items": items})
                except AuthenticationError as exc:
                    self._json(HTTPStatus.UNAUTHORIZED, {"error": str(exc)})
            return

        self._json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path

        if path == "/auth/login":
            with closing(connect(Path(self.server.db_path))) as conn:
                try:
                    body = self._read_body()
                    user, token = authenticate(conn, str(body["email"]), str(body["password"]))
                    self._json(
                        HTTPStatus.OK,
                        {"token": token, "user": {"id": user.id, "naam": user.naam, "rol": user.rol}},
                    )
                except (AuthenticationError, KeyError, json.JSONDecodeError) as exc:
                    self._json(HTTPStatus.UNAUTHORIZED, {"error": str(exc)})
            return

        with closing(connect(Path(self.server.db_path))) as conn:
            try:
                actor = self._auth_actor(conn)
                body = self._read_body()
                service = PlanningAppService(conn)

                if path == "/planning-items":
                    if actor.role not in {"planner", "administratie"}:
                        raise AuthorizationError("Alleen planner/administratie kan planning toevoegen.")
                    cursor = conn.execute(
                        """
                        INSERT INTO planning_items
                        (medewerker_id, project_id, machine_id, starttijd, eindtijd, item_type, notitie)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            int(body["medewerker_id"]),
                            int(body["project_id"]),
                            body.get("machine_id"),
                            str(body["starttijd"]),
                            str(body["eindtijd"]),
                            str(body.get("item_type", "werk")),
                            str(body.get("notitie", "")),
                        ),
                    )
                    conn.commit()
                    self._json(HTTPStatus.CREATED, {"id": int(cursor.lastrowid)})
                    return

                if path == "/hour-rules":
                    row_id = service.add_hour_rule(
                        actor=actor,
                        urenregistratie_id=int(body["urenregistratie_id"]),
                        handeling=str(body["handeling"]),
                        starttijd=datetime.fromisoformat(str(body["starttijd"])),
                        eindtijd=datetime.fromisoformat(str(body["eindtijd"])),
                        pauze_minuten=int(body.get("pauze_minuten", 0)),
                        op_zaak=bool(body.get("op_zaak", False)),
                        notitie=str(body.get("notitie", "")),
                    )
                    self._json(HTTPStatus.CREATED, {"id": row_id})
                    return

                if path == "/registration-status":
                    service.set_registration_status(
                        actor=actor,
                        urenregistratie_id=int(body["urenregistratie_id"]),
                        new_status=str(body["status"]),
                    )
                    self._json(HTTPStatus.OK, {"status": "updated"})
                    return

                self._json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
            except AuthenticationError as exc:
                self._json(HTTPStatus.UNAUTHORIZED, {"error": str(exc)})
            except AuthorizationError as exc:
                self._json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
            except (DomainError, KeyError, ValueError, json.JSONDecodeError) as exc:
                self._json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})


def run_server(db_path: str = "planning_app.db", host: str = "0.0.0.0", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), ApiHandler)
    server.db_path = db_path
    print(f"Planning API listening on http://{host}:{port} using {db_path}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
