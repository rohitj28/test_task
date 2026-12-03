"""AI-assisted synthetic regression cases."""
import json
from pathlib import Path
import unittest
from closure_gate import evaluate

def sample():
    return json.loads(Path(__file__).with_name("closure-example.json").read_text())

class ClosureTests(unittest.TestCase):
    def test_ready(self):
        result = evaluate(sample())
        self.assertTrue(result["closure_review_candidate"])
        self.assertTrue(result["human_approval_required"])

    def test_stale(self):
        r = sample()
        r["timestamped_restoration"]["evidence"]["routing"]["observed_at"] = "2026-01-01T11:40:00Z"
        self.assertFalse(evaluate(r)["closure_review_candidate"])

    def test_overdue(self):
        r = sample()
        r["last_update"] = "2026-01-01T11:45:00Z"
        self.assertFalse(evaluate(r)["closure_review_candidate"])

    def test_missing_attestation(self):
        r = sample()
        r["restoration_evidence"]["redundancy"] = False
        self.assertFalse(evaluate(r)["closure_review_candidate"])

    def test_clock_mismatch(self):
        r = sample()
        r["timestamped_restoration"]["as_of"] = "2026-01-01T12:01:00Z"
        with self.assertRaises(ValueError):
            evaluate(r)

    def test_predates_incident(self):
        r = sample()
        r["timestamped_restoration"]["restored_at"] = "2026-01-01T09:59:00Z"
        with self.assertRaises(ValueError):
            evaluate(r)
