"""Synthetic freshness regression cases."""
import unittest
from freshness import gate

class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.now = "2026-12-01T12:00:00Z"
        self.sub = dict(id="demo", management_group="corp", policy_compliant=True,
                        activity_log_export=True, standing_owner=False,
                        observed_at="2026-12-01T11:45:00Z")
        self.data = dict(required_management_group="corp", expected_subscriptions=["demo"],
                         subscriptions=[self.sub])

    def test_boundary(self):
        self.assertTrue(gate(self.data, self.now)["ready"])

    def test_stale(self):
        self.sub["observed_at"] = "2026-12-01T11:44:59Z"
        self.assertFalse(gate(self.data, self.now)["ready"])

    def test_future(self):
        self.sub["observed_at"] = "2026-12-01T12:00:01Z"
        self.assertFalse(gate(self.data, self.now)["ready"])

    def test_missing(self):
        del self.sub["observed_at"]
        self.assertFalse(gate(self.data, self.now)["ready"])

    def test_naive(self):
        self.sub["observed_at"] = "2026-12-01T11:59:00"
        self.assertFalse(gate(self.data, self.now)["ready"])

    def test_offset(self):
        self.sub["observed_at"] = "2026-12-01T12:59:00+01:00"
        self.assertTrue(gate(self.data, self.now)["ready"])

    def test_drift_preserved(self):
        self.sub["standing_owner"] = True
        self.assertFalse(gate(self.data, self.now)["ready"])

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            gate(self.data, self.now, True)
