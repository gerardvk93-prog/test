from __future__ import annotations

import json
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .database import connect
from .service import Actor, AuthorizationError, DomainError, PlanningAppService


class ApiHandler(BaseHTTPRequestHandler):
    server_version = "PlanningAppAPI/0.1"

    def _json(self, code: int, payload: dict[str, Any]) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def _actor_from_headers(self) -> Actor:
        user_id = int(self.headers.get("X-User-Id", "0"))
        role = self.headers.get("X-Role", "")
        if user_id <= 0 or role not in {"planner", "administratie", "medewerker"}:
            raise AuthorizationError("Ontbrekende of ongeldige actor headers.")
        return Actor(user_id=user_id, role=role)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._json(HTTPStatus.OK, {"status": "ok"})
            return

        if parsed.path == "/registrations":
            try:
                actor = self._actor_from_headers()
                conn = connect(Path(self.server.db_path))
                query = "SELECT id, medewerker_id, klant_id, project_id, datum, status FROM uren_registraties"
                params: list[Any] = []
                if actor.role == "medewerker":
                    query += " WHERE medewerker_id = ?"
                    params.append(actor.user_id)
                rows = [dict(row) for row in conn.execute(query, params).fetchall()]
                conn.close()
                self._json(HTTPStatus.OK, {"items": rows})
                return
            except AuthorizationError as exc:
                self._json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
                return

        self._json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        try:
            actor = self._actor_from_headers()
            body = self._body()
            conn = connect(Path(self.server.db_path))
            service = PlanningAppService(conn)

            if parsed.path == "/hour-rules":
                new_id = service.add_hour_rule(
                    actor=actor,
                    urenregistratie_id=int(body["urenregistratie_id"]),
                    handeling=str(body["handeling"]),
                    starttijd=datetime.fromisoformat(body["starttijd"]),
                    eindtijd=datetime.fromisoformat(body["eindtijd"]),
                    pauze_minuten=int(body.get("pauze_minuten", 0)),
                    op_zaak=bool(body.get("op_zaak", False)),
                    notitie=str(body.get("notitie", "")),
                )
                conn.close()
                self._json(HTTPStatus.CREATED, {"id": new_id})
                return

            if parsed.path == "/registration-status":
                service.set_registration_status(
                    actor=actor,
                    urenregistratie_id=int(body["urenregistratie_id"]),
                    new_status=str(body["status"]),
                )
                conn.close()
                self._json(HTTPStatus.OK, {"status": "updated"})
                return

            conn.close()
            self._json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
        except AuthorizationError as exc:
            self._json(HTTPStatus.FORBIDDEN, {"error": str(exc)})
        except (DomainError, ValueError, KeyError, json.JSONDecodeError) as exc:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})


def run_server(db_path: str = "planning_app.db", host: str = "0.0.0.0", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), ApiHandler)
    server.db_path = db_path
    print(f"Planning API listening on http://{host}:{port} using {db_path}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
