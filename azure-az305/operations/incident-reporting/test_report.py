import json
import unittest
from pathlib import Path
from report import report

class ReportTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("example.json").read_text())
    def test_due(self):
        self.assertTrue(report(self.data)["update_due"])
    def test_elapsed(self):
        self.assertEqual(report(self.data)["elapsed_minutes"], 30)
    def test_missing_probe(self):
        self.assertEqual(report(self.data)["status"], "investigating")
    def test_restoration(self):
        self.data["verification"] = dict.fromkeys(self.data["verification"], True)
        self.assertEqual(report(self.data)["status"], "restoration candidate")
    def test_string_boolean(self):
        self.data["verification"]["telemetry"] = "false"
        with self.assertRaises(ValueError):
            report(self.data)
    def test_future_open(self):
        self.data["opened"] = "2026-01-01T13:00:00Z"
        with self.assertRaises(ValueError):
            report(self.data)
    def test_naive_time(self):
        self.data["as_of"] = "2026-01-01T12:30:00"
        with self.assertRaises(ValueError):
            report(self.data)

    def test_deadline_exact(self):
        self.data["next_update"] = self.data["as_of"]
        self.assertTrue(report(self.data)["update_due"])
    def test_future_deadline(self):
        self.data["next_update"] = "2099-01-01T00:00:00Z"
        self.assertFalse(report(self.data)["update_due"])
    def test_blank_owner(self):
        self.data["owner"] = " "
        with self.assertRaises(ValueError):
            report(self.data)
    def test_missing_owner_approval(self):
        del self.data["verification"]["owner_approval"]
        with self.assertRaises(ValueError):
            report(self.data)
    def test_unsupported_priority(self):
        self.data["priority"] = "P3"
        with self.assertRaises(ValueError):
            report(self.data)

    def test_exact_deadline_not_escalated(self):
        result = report(self.data)
        self.assertEqual(result["update_overdue_seconds"], 0)
        self.assertFalse(result["communications_escalation_required"])

    def test_p1_escalation_boundary(self):
        self.data["as_of"] = "2026-01-01T12:35:00Z"
        self.assertTrue(report(self.data)["communications_escalation_required"])

    def test_p1_before_boundary(self):
        self.data["as_of"] = "2026-01-01T12:34:59Z"
        self.assertFalse(report(self.data)["communications_escalation_required"])

    def test_p2_escalation_boundary(self):
        self.data["priority"] = "P2"
        self.data["as_of"] = "2026-01-01T12:45:00Z"
        self.assertTrue(report(self.data)["communications_escalation_required"])

    def test_future_deadline_zero_overdue(self):
        self.data["next_update"] = "2026-01-01T12:45:00Z"
        self.assertEqual(report(self.data)["update_overdue_seconds"], 0)

if __name__ == "__main__":
    unittest.main()
