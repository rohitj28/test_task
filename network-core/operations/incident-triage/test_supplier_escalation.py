import json
import unittest
from pathlib import Path
from supplier_escalation import assess

class SupplierTests(unittest.TestCase):
    def setUp(self):
        self.r = json.loads(Path(__file__).with_name("supplier-example.json").read_text())

    def test_overdue_update(self):
        self.assertEqual(assess(self.r)["flags"], ["update_overdue"])

    def test_fresh_update(self):
        self.r["last_update_at"] = "2026-12-04T09:45:00Z"
        self.assertFalse(assess(self.r)["escalation_required"])

    def test_missing_ack(self):
        self.r.update(acknowledged_at=None, last_update_at=None)
        self.assertEqual(assess(self.r)["flags"], ["ack_overdue"])

    def test_late_ack(self):
        self.r.update(acknowledged_at="2026-12-04T09:20:00Z", last_update_at="2026-12-04T09:45:00Z")
        self.assertEqual(assess(self.r)["flags"], ["ack_late"])

    def test_future_update(self):
        self.r["last_update_at"] = "2026-12-04T10:01:00Z"
        with self.assertRaises(ValueError):
            assess(self.r)

    def test_boolean_interval(self):
        self.r["ack_minutes"] = True
        with self.assertRaises(ValueError):
            assess(self.r)

    def test_deadline_boundary(self):
        self.r["assessed_at"] = "2026-12-04T09:50:00Z"
        self.assertTrue(assess(self.r)["escalation_required"])

    def test_warning_boundary(self):
        self.r["assessed_at"] = "2026-12-04T09:40:00Z"
        result = assess(self.r)
        self.assertEqual(result["deadline_risk"], "at_risk")
        self.assertEqual(result["remaining_seconds"], 600)
        self.assertFalse(result["escalation_required"])

    def test_historical_only(self):
        self.r.update(acknowledged_at="2026-12-04T09:20:00Z", last_update_at="2026-12-04T09:55:00Z")
        result = assess(self.r)
        self.assertEqual(result["historical_breaches"], ["ack_late"])
        self.assertEqual(result["deadline_risk"], "on_track")
        self.assertFalse(result["escalation_required"])

    def test_missing_ack_warning(self):
        self.r.update(acknowledged_at=None, last_update_at=None, assessed_at="2026-12-04T09:05:00Z")
        self.assertEqual(assess(self.r)["deadline_risk"], "at_risk")

    def test_invalid_warning(self):
        self.r["warning_minutes"] = True
        with self.assertRaises(ValueError):
            assess(self.r)

    def test_ack_deadline_overflow(self):
        self.r.update(opened_at="9999-12-31T23:55:00Z", assessed_at="9999-12-31T23:56:00Z", acknowledged_at=None, last_update_at=None)
        with self.assertRaisesRegex(ValueError, "range: ack"):
            assess(self.r)

    def test_update_deadline_overflow(self):
        self.r.update(opened_at="9999-12-31T22:00:00Z", assessed_at="9999-12-31T23:59:00Z", acknowledged_at="9999-12-31T22:10:00Z", last_update_at="9999-12-31T23:50:00Z")
        with self.assertRaisesRegex(ValueError, "range: update"):
            assess(self.r)
