from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP


class HourValidationError(ValueError):
    """Raised when an hour entry violates business rules."""


@dataclass(frozen=True)
class HourEntry:
    medewerker_id: int
    project_id: int
    handeling: str
    starttijd: datetime
    eindtijd: datetime
    pauze_minuten: int = 0
    op_zaak: bool = False
    notitie: str = ""


@dataclass(frozen=True)
class CalculatedHourEntry:
    bruto_uren: Decimal
    netto_uren: Decimal
    facturabel: bool


def _round_hours(hours: Decimal) -> Decimal:
    return hours.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_hours(entry: HourEntry) -> CalculatedHourEntry:
    """Validate and calculate billable/net hours.

    Rules from MVP design:
    - end time must be after start time;
    - break cannot be negative;
    - break cannot exceed total duration;
    - all entries are billable except category `op zaak`.
    """

    if entry.eindtijd <= entry.starttijd:
        raise HourValidationError("Eindtijd moet later zijn dan starttijd.")

    if entry.pauze_minuten < 0:
        raise HourValidationError("Pauze kan niet negatief zijn.")

    total_minutes = int((entry.eindtijd - entry.starttijd).total_seconds() // 60)

    if entry.pauze_minuten > total_minutes:
        raise HourValidationError("Pauze kan niet groter zijn dan de totale duur.")

    netto_minutes = total_minutes - entry.pauze_minuten
    bruto_hours = Decimal(total_minutes) / Decimal(60)
    netto_hours = Decimal(netto_minutes) / Decimal(60)

    return CalculatedHourEntry(
        bruto_uren=_round_hours(bruto_hours),
        netto_uren=_round_hours(netto_hours),
        facturabel=not entry.op_zaak,
    )


def status_transition_allowed(van: str, naar: str) -> bool:
    """State machine for Concept -> Aangeboden -> Afgehandeld with optional reopen."""

    transitions = {
        "Concept": {"Aangeboden"},
        "Aangeboden": {"Afgehandeld", "Concept"},
        "Afgehandeld": {"Concept"},
    }
    return naar in transitions.get(van, set())
