from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import sqlite3

from .hours import HourEntry, calculate_hours, status_transition_allowed


class AuthorizationError(PermissionError):
    pass


class DomainError(ValueError):
    pass


@dataclass(frozen=True)
class Actor:
    user_id: int
    role: str  # planner, administratie, medewerker


def _ensure_role(actor: Actor, allowed: set[str]) -> None:
    if actor.role not in allowed:
        raise AuthorizationError(f"Rol '{actor.role}' heeft geen toegang tot deze actie.")


class PlanningAppService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def add_hour_rule(
        self,
        actor: Actor,
        urenregistratie_id: int,
        handeling: str,
        starttijd: datetime,
        eindtijd: datetime,
        pauze_minuten: int,
        op_zaak: bool,
        notitie: str = "",
    ) -> int:
        registration = self.conn.execute(
            "SELECT id, medewerker_id, status, project_id FROM uren_registraties WHERE id = ?",
            (urenregistratie_id,),
        ).fetchone()
        if registration is None:
            raise DomainError("Urenregistratie niet gevonden.")

        if actor.role == "medewerker" and registration["medewerker_id"] != actor.user_id:
            raise AuthorizationError("Medewerker kan alleen eigen uren registreren.")

        if registration["status"] != "Concept":
            raise DomainError("Urenregel kan alleen worden toegevoegd in status Concept.")

        entry = HourEntry(
            medewerker_id=registration["medewerker_id"],
            project_id=registration["project_id"],
            handeling=handeling,
            starttijd=starttijd,
            eindtijd=eindtijd,
            pauze_minuten=pauze_minuten,
            op_zaak=op_zaak,
            notitie=notitie,
        )
        result = calculate_hours(entry)

        cursor = self.conn.execute(
            """
            INSERT INTO uur_regels (
              urenregistratie_id, handeling, starttijd, eindtijd,
              pauze_minuten, netto_uren, facturabel, notitie
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                urenregistratie_id,
                handeling,
                starttijd.isoformat(),
                eindtijd.isoformat(),
                pauze_minuten,
                float(result.netto_uren),
                1 if result.facturabel else 0,
                notitie,
            ),
        )
        self.conn.commit()
        return int(cursor.lastrowid)

    def set_registration_status(self, actor: Actor, urenregistratie_id: int, new_status: str) -> None:
        registration = self.conn.execute(
            "SELECT id, status FROM uren_registraties WHERE id = ?", (urenregistratie_id,)
        ).fetchone()
        if registration is None:
            raise DomainError("Urenregistratie niet gevonden.")

        current_status = registration["status"]
        if not status_transition_allowed(current_status, new_status):
            raise DomainError(f"Ongeldige statusovergang: {current_status} -> {new_status}")

        if new_status == "Aangeboden":
            _ensure_role(actor, {"planner"})
        elif new_status == "Afgehandeld":
            _ensure_role(actor, {"administratie"})
        elif new_status == "Concept":
            _ensure_role(actor, {"planner", "administratie"})

        self.conn.execute(
            "UPDATE uren_registraties SET status = ? WHERE id = ?",
            (new_status, urenregistratie_id),
        )
        self.conn.execute(
            """
            INSERT INTO audit_log (entity_type, entity_id, actie, uitgevoerd_door, oude_waarde, nieuwe_waarde)
            VALUES ('uren_registraties', ?, 'status_update', ?, ?, ?)
            """,
            (urenregistratie_id, actor.user_id, current_status, new_status),
        )
        self.conn.commit()
