"""AI-assisted synthetic regression: conflicting evidence and exact gap boundaries.
Python 3.11+, offline. Run python -m unittest -v test_platform_boundaries.
No live changes; rollback by reverting this commit.
"""
import unittest
from datetime import datetime, timedelta, timezone
from platform_gate import REQUIRED, assess_window

class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        self.approved = {name: ["a", "b"] for name in REQUIRED}
        self.rows = [dict(check=name, source=source, ok=True,
                          timestamp=(self.now-timedelta(minutes=m)).isoformat())
                     for name in REQUIRED for source in ("a", "b")
                     for m in (10, 5, 0)]

    def test_exact_gap(self):
        self.assertTrue(assess_window(self.rows, self.approved, self.now, min_sources=2)["candidate"])

    def test_conflicting_duplicate(self):
        result = assess_window(self.rows + [dict(self.rows[0], ok=False)], self.approved, self.now)
        self.assertIn("failed_probe_in_window", result["diagnostics"][REQUIRED[0]]["reasons"])

    def test_order_independence(self):
        self.assertEqual(assess_window(self.rows, self.approved, self.now),
                         assess_window(list(reversed(self.rows)), self.approved, self.now))

    def test_gap_one_second_over(self):
        rows = [dict(r, timestamp=(self.now-timedelta(minutes=5, seconds=1)).isoformat())
                if r["timestamp"] == (self.now-timedelta(minutes=5)).isoformat() else r
                for r in self.rows]
        self.assertFalse(assess_window(rows, self.approved, self.now)["candidate"])

if __name__ == "__main__":
    unittest.main()
