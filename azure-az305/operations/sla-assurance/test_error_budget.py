"""AI-assisted synthetic regression tests."""
import unittest
from error_budget import budget

class BudgetTests(unittest.TestCase):
    def data(self):
        return dict(window_start="2026-01-01T00:00:00Z",
                    window_end="2026-01-01T01:00:00Z",
                    target_percent=99, evidence_complete=True, outages=[])

    def test_unused(self):
        self.assertEqual(budget(self.data())["remaining_seconds"], 36)

    def test_exhausted(self):
        d = self.data()
        d["outages"] = [dict(start=d["window_start"], end="2026-01-01T00:01:00Z")]
        self.assertEqual(budget(d)["remaining_seconds"], -24)

    def test_unknown(self):
        d = self.data()
        d["evidence_complete"] = False
        self.assertEqual(budget(d)["status"], "unknown")

    def test_zero_budget(self):
        d = self.data()
        d["target_percent"] = 100
        self.assertIsNone(budget(d)["burn_ratio"])
