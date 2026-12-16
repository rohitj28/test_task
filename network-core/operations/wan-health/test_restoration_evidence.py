"""AI-assisted synthetic regression cases."""
import unittest
import json
from pathlib import Path
from restoration_evidence import evaluate

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("restoration-evidence.json").read_text())
    def test_independent(self):
        self.assertTrue(evaluate(self.data)["candidate"])
    def test_duplicate_source(self):
        self.data["probes"][1]["source"] = "probe-a"
        self.assertFalse(evaluate(self.data)["candidate"])
    def test_old_probe(self):
        self.data["probes"][1]["at"] = self.data["restored_at"]
        self.assertFalse(evaluate(self.data)["candidate"])
    def test_missing_inventory(self):
        self.data["expected"].append("synthetic-b")
        self.assertEqual(evaluate(self.data)["blocked"], ["synthetic-b"])

    def test_future_probe(self):
        self.data["assessed_at"] = self.data["restored_at"]
        with self.assertRaisesRegex(ValueError, "future probe"):
            evaluate(self.data)

    def test_renewed_failure(self):
        probe = dict(self.data["probes"][1], passed=False)
        self.data["probes"].insert(0, probe)
        self.assertFalse(evaluate(self.data)["candidate"])

    def test_non_boolean(self):
        self.data["probes"][0]["passed"] = "false"
        with self.assertRaisesRegex(ValueError, "boolean"):
            evaluate(self.data)

    def test_naive_assessment(self):
        self.data["assessed_at"] = "2026-12-15T12:00:00"
        with self.assertRaisesRegex(ValueError, "assessment"):
            evaluate(self.data)
