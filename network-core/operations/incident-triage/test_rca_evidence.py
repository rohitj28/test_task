"""AI-assisted synthetic reference regression tests."""
import unittest
import json
from pathlib import Path
from rca_evidence import assess

class RCATests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(Path(__file__).with_name("rca_example.json").read_text())

    def test_complete(self):
        self.assertEqual(assess(self.record), {"review_ready": True, "gaps": [], "approval_required": True})

    def test_unknown_reference(self):
        self.record["hypothesis_evidence"] = ["unknown"]
        self.assertIn("unsubstantiated:hypothesis", assess(self.record)["gaps"])

    def test_missing_counterevidence(self):
        del self.record["counterevidence"]
        self.assertFalse(assess(self.record)["review_ready"])

    def test_missing_owner(self):
        del self.record["actions"][0]["owner"]
        self.assertIn("incomplete:action:0", assess(self.record)["gaps"])

    def test_invalid_evidence(self):
        self.record["evidence"] = []
        with self.assertRaises(ValueError):
            assess(self.record)

    def test_invalid_deadline_boundaries(self):
        for value in ("2026-02-29", "2026-13-01", "20261206", "2026-12-06T00:00:00Z"):
            with self.subTest(value=value):
                self.record["actions"][0]["due"] = value
                self.assertIn("invalid:action_due:0", assess(self.record)["gaps"])

    def test_valid_leap_day(self):
        self.record["actions"][0]["due"] = "2028-02-29"
        self.assertTrue(assess(self.record)["review_ready"])

    def test_invalid_top_level(self):
        for value in (None, [], "incident"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                assess(value)

    def test_multiple_actions_report_index(self):
        self.record["actions"].append({"owner": "Synthetic team", "due": "2026-02-30", "verification": "Replay fixture"})
        self.assertIn("invalid:action_due:1", assess(self.record)["gaps"])

if __name__ == "__main__":
    unittest.main()
