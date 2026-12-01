import unittest
from datetime import datetime, timezone
from health import assess

class HealthTests(unittest.TestCase):
    now = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    def row(self, state="up", stamp="2026-01-01T12:00:00+00:00"):
        return {"link":"wan-a", "state":state, "timestamp":stamp}
    def test_healthy(self):
        self.assertTrue(assess(["wan-a"], [self.row()], self.now)["restoration_candidate"])
    def test_missing(self):
        self.assertEqual(assess(["wan-a"], [], self.now)["links"]["wan-a"], "missing")
    def test_stale(self):
        self.assertEqual(assess(["wan-a"], [self.row(stamp="2026-01-01T11:54:59+00:00")], self.now)["links"]["wan-a"], "stale")
    def test_degraded(self):
        self.assertFalse(assess(["wan-a"], [self.row("degraded")], self.now)["restoration_candidate"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            assess(["wan-a"], [self.row(), self.row()], self.now)
    def test_future(self):
        with self.assertRaises(ValueError):
            assess(["wan-a"], [self.row(stamp="2026-01-01T12:00:01+00:00")], self.now)
