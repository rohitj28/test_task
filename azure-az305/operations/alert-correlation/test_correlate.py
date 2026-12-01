"""AI-assisted synthetic regression tests."""
import unittest
from correlate import correlate

class CorrelationTests(unittest.TestCase):
    def setUp(self):
        self.a = dict(id="a", service="checkout", signal="availability", observed_at="2026-12-01T00:50:00Z")
        self.data = dict(as_of="2026-12-01T01:00:00Z", alerts=[self.a])
    def test_review(self):
        self.assertTrue(correlate(self.data)[0]["review_required"])
    def test_duplicate(self):
        self.data["alerts"].append(dict(self.a))
        self.assertEqual(correlate(self.data)[0]["alert_ids"], ["a"])
    def test_conflict(self):
        self.data["alerts"].append(dict(self.a, signal="latency"))
        with self.assertRaises(ValueError):
            correlate(self.data)
    def test_stale(self):
        self.a["observed_at"] = "2026-12-01T00:00:00Z"
        self.assertEqual(correlate(self.data), [])
    def test_future(self):
        self.a["observed_at"] = "2026-12-01T02:00:00Z"
        with self.assertRaises(ValueError):
            correlate(self.data)
    def test_separate_services(self):
        self.data["alerts"].append(dict(self.a, id="b", service="billing"))
        self.assertEqual(len(correlate(self.data)), 2)
    def test_latency_only(self):
        self.a["signal"] = "latency"
        self.assertFalse(correlate(self.data)[0]["review_required"])
