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

if __name__ == "__main__":
    unittest.main()
