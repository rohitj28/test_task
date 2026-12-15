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
