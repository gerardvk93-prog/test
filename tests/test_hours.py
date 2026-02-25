import unittest
from datetime import datetime

from src.planning_app.hours import (
    HourEntry,
    HourValidationError,
    calculate_hours,
    status_transition_allowed,
)


class TestHours(unittest.TestCase):
    def test_calculate_hours_with_break(self):
        entry = HourEntry(
            medewerker_id=1,
            project_id=10,
            handeling="kluiten",
            starttijd=datetime(2026, 1, 10, 13, 0),
            eindtijd=datetime(2026, 1, 10, 17, 0),
            pauze_minuten=30,
        )

        result = calculate_hours(entry)
        self.assertEqual(str(result.bruto_uren), "4.00")
        self.assertEqual(str(result.netto_uren), "3.50")
        self.assertTrue(result.facturabel)

    def test_op_zaak_not_billable(self):
        entry = HourEntry(
            medewerker_id=1,
            project_id=10,
            handeling="op zaak",
            starttijd=datetime(2026, 1, 10, 8, 0),
            eindtijd=datetime(2026, 1, 10, 9, 0),
            op_zaak=True,
        )

        result = calculate_hours(entry)
        self.assertFalse(result.facturabel)

    def test_end_before_start_raises(self):
        entry = HourEntry(
            medewerker_id=1,
            project_id=10,
            handeling="frezen",
            starttijd=datetime(2026, 1, 10, 10, 0),
            eindtijd=datetime(2026, 1, 10, 9, 0),
        )

        with self.assertRaises(HourValidationError):
            calculate_hours(entry)

    def test_pause_cannot_exceed_duration(self):
        entry = HourEntry(
            medewerker_id=1,
            project_id=10,
            handeling="zaaien",
            starttijd=datetime(2026, 1, 10, 10, 0),
            eindtijd=datetime(2026, 1, 10, 11, 0),
            pauze_minuten=61,
        )

        with self.assertRaises(HourValidationError):
            calculate_hours(entry)

    def test_status_transitions(self):
        self.assertTrue(status_transition_allowed("Concept", "Aangeboden"))
        self.assertTrue(status_transition_allowed("Aangeboden", "Afgehandeld"))
        self.assertTrue(status_transition_allowed("Afgehandeld", "Concept"))
        self.assertFalse(status_transition_allowed("Concept", "Afgehandeld"))


if __name__ == "__main__":
    unittest.main()
