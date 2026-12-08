"""AI-assisted synthetic regression tests."""
import copy
import json
from pathlib import Path
import unittest
from change_gate import gate

class GateTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("change-example.json").read_text())

    def test_recovery(self):
        result = gate(**self.data)
        self.assertTrue(result["approved"])
        self.assertEqual(result["recovered"], ["https"])

    def test_regression(self):
        result = gate(self.data["after"], self.data["before"])
        self.assertFalse(result["approved"])
        self.assertEqual(result["regressions"], ["https"])

    def test_duplicate(self):
        self.data["after"]["probes"].append(copy.deepcopy(self.data["after"]["probes"][0]))
        with self.assertRaises(ValueError):
            gate(**self.data)

    def test_changed_intent(self):
        self.data["after"]["probes"][0]["expected"] = "deny"
        with self.assertRaises(ValueError):
            gate(**self.data)

    def test_negative_required(self):
        for snapshot in self.data.values():
            snapshot["probes"].pop()
        with self.assertRaises(ValueError):
            gate(**self.data)

if __name__ == "__main__":
    unittest.main()
