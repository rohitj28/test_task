"""AI-assisted synthetic regression cases."""
import copy
import json
from pathlib import Path
import unittest
from ordered_probes import evaluate

class OrderedTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("ordered-example.json").read_text())

    def test_earlier_deny(self):
        self.assertEqual(evaluate(self.data)[0]["matched"], "broad-deny")
        self.assertFalse(evaluate(self.data)[0]["pass"])

    def test_reorder(self):
        self.data["rules"].reverse()
        self.assertTrue(evaluate(self.data)[0]["pass"])

    def test_implicit_deny(self):
        self.data["probes"][0]["source"] = "203.0.113.1"
        self.assertIsNone(evaluate(self.data)[0]["matched"])

    def test_wrong_zone(self):
        self.data["probes"][0]["to_zone"] = "other"
        self.assertIsNone(evaluate(self.data)[0]["matched"])

    def test_missing_object(self):
        del self.data["objects"]["clients"]
        with self.assertRaises(KeyError):
            evaluate(self.data)

    def test_empty_probes(self):
        self.data["probes"] = []
        with self.assertRaises(ValueError):
            evaluate(self.data)

if __name__ == "__main__":
    unittest.main()
