import json
import unittest
from pathlib import Path
from emergency_change import assess

class EmergencyTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(Path(__file__).with_name("emergency-example.json").read_text())

    def test_candidate(self):
        self.assertTrue(assess(self.record)["review_candidate"])
        self.assertTrue(assess(self.record)["human_approval_required"])

    def test_expired(self):
        self.record["assessed_at"] = self.record["window_end"]
        self.assertIn("outside_window", assess(self.record)["blockers"])

    def test_independence(self):
        self.record["approver"] = self.record["implementer"]
        self.assertIn("approval_not_independent", assess(self.record)["blockers"])

    def test_missing_supplier(self):
        del self.record["supplier_ticket"]
        self.assertIn("missing_supplier_ticket", assess(self.record)["blockers"])

    def test_string_boolean(self):
        self.record["backup_verified"] = "true"
        self.assertIn("backup_verified", assess(self.record)["blockers"])

    def test_rollback(self):
        self.record["rollback_triggered"] = True
        self.assertFalse(assess(self.record)["review_candidate"])

    def test_invalid_window(self):
        self.record["window_end"] = self.record["window_start"]
        with self.assertRaises(ValueError):
            assess(self.record)

    def test_normalised_identity(self):
        self.record["approver"] = " Operator-A "
        self.record["implementer"] = "operator-a"
        self.assertIn("approval_not_independent", assess(self.record)["blockers"])

    def test_invalid_clock_types(self):
        for value in (None, 123, [], "2026-12-04T09:00:00"):
            with self.subTest(value=value):
                self.record["assessed_at"] = value
                with self.assertRaises(ValueError):
                    assess(self.record)

    def test_missing_clock(self):
        del self.record["window_start"]
        with self.assertRaises(ValueError):
            assess(self.record)

    def test_non_object(self):
        with self.assertRaises(ValueError):
            assess([])
