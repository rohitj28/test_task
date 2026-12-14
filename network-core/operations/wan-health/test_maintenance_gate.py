"""Synthetic regression cases."""
import json
import unittest
from pathlib import Path
from maintenance_gate import assess

class GateTests(unittest.TestCase):
    def setUp(self):
        self.d = json.loads(Path(__file__).with_name("maintenance_gate.json").read_text())
    def test_ready_not_authorized(self):
        r = assess(self.d)
        self.assertTrue(r["review_ready"])
        self.assertFalse(r["automatic_authorization"])
    def test_missing(self):
        self.d["checks"].pop()
        self.assertFalse(assess(self.d)["review_ready"])
    def test_duplicate(self):
        self.d["checks"].append(self.d["checks"][0])
        with self.assertRaises(ValueError):
            assess(self.d)
    def test_stale(self):
        self.d["checks"][0]["observed"] = "2026-01-01T10:00:00+00:00"
        self.assertFalse(assess(self.d)["review_ready"])
    def test_future(self):
        self.d["checks"][0]["observed"] = "2026-01-01T10:11:00+00:00"
        with self.assertRaises(ValueError):
            assess(self.d)
    def test_self_approval(self):
        self.d["approver"] = self.d["owner"].upper()
        self.assertFalse(assess(self.d)["review_ready"])
    def test_end_exclusive(self):
        self.d["now"] = self.d["end"]
        self.assertIn("outside_window", assess(self.d)["gaps"])
    def test_unapproved(self):
        self.d["approved"] = False
        self.assertFalse(assess(self.d)["review_ready"])

if __name__ == "__main__":
    unittest.main()
