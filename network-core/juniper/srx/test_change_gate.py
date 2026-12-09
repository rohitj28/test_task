"""AI-assisted synthetic regression tests."""
import copy
import json
from pathlib import Path
import unittest
from change_gate import gate, validate_freshness

class GateTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("change-example.json").read_text())

        self.approved = json.loads(Path(__file__).with_name("approved-probes.json").read_text())

    def run_gate(self, **kwargs):
        return gate(**self.data, approved_probes=self.approved, **({"as_of": "2026-01-01T10:10:00Z"} | kwargs))

    def test_freshness(self):
        self.data["before"]["captured_at"] = "2026-01-01T10:00:00Z"
        self.data["after"]["captured_at"] = "2026-01-01T10:05:00Z"
        self.assertTrue(self.run_gate(as_of="2026-01-01T10:10:00Z")["approved"])
        for clock in ("2026-01-01T10:30:00Z", "2026-01-01T10:04:00Z", "2026-01-01T10:10:00"):
            with self.subTest(clock=clock), self.assertRaises(ValueError):
                self.run_gate(as_of=clock)

    def test_reversed_timestamps(self):
        self.data["before"]["captured_at"] = "2026-01-01T10:06:00Z"
        self.data["after"]["captured_at"] = "2026-01-01T10:05:00Z"
        with self.assertRaises(ValueError):
            self.run_gate(as_of="2026-01-01T10:10:00Z")

    def test_recovery(self):
        result = self.run_gate()
        self.assertTrue(result["approved"])
        self.assertEqual(result["recovered"], ["https"])

    def test_regression(self):
        before, after = self.data["before"], self.data["after"]
        before["rules"], after["rules"] = after["rules"], before["rules"]
        result = self.run_gate()
        self.assertFalse(result["approved"])
        self.assertEqual(result["regressions"], ["https"])

    def test_duplicate(self):
        self.data["after"]["probes"].append(copy.deepcopy(self.data["after"]["probes"][0]))
        with self.assertRaises(ValueError):
            self.run_gate()

    def test_changed_intent(self):
        self.data["after"]["probes"][0]["expected"] = "deny"
        with self.assertRaises(ValueError):
            self.run_gate()

    def test_negative_required(self):
        self.approved.pop()
        for snapshot in self.data.values():
            snapshot["probes"].pop()
        with self.assertRaises(ValueError):
            self.run_gate()

    def test_shared_intent_tampering(self):
        for snapshot in self.data.values():
            snapshot["probes"][0]["source"] = "192.0.2.99"
        with self.assertRaisesRegex(ValueError, "approved probe inventory"):
            self.run_gate()

    def test_clock_required(self):
        with self.assertRaises(TypeError):
            gate(**self.data, approved_probes=self.approved)

    def test_boundary(self):
        self.assertTrue(self.run_gate(as_of="2026-01-01T10:20:00Z")["approved"])
        with self.assertRaises(ValueError):
            self.run_gate(as_of="2026-01-01T10:20:01Z")

    def test_invalid_timestamp_type(self):
        with self.assertRaises(ValueError):
            self.run_gate(as_of=None)

if __name__ == "__main__":
    unittest.main()
