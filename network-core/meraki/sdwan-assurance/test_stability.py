"""AI-assisted synthetic regression cases."""
import unittest
from unittest.mock import patch
from stability import gate

class StabilityTests(unittest.TestCase):
    def setUp(self):
        self.samples = [{"timestamp": f"2026-01-01T00:0{i}:00Z", "snapshot": {}} for i in range(6)]
        self.now = "2026-01-01T00:05:00Z"
        self.mock = patch("stability.classify", return_value={"resilience_verified": True})
        self.classify = self.mock.start()
        self.addCleanup(self.mock.stop)

    def test_healthy(self):
        self.assertTrue(gate(self.samples,self.now)["ready_for_review"])
    def test_short(self):
        self.assertFalse(gate(self.samples[1:],self.now)["ready_for_review"])
    def test_gap(self):
        self.assertFalse(gate(self.samples[:1]+self.samples[3:],self.now)["ready_for_review"])
    def test_stale(self):
        self.assertFalse(gate(self.samples,"2026-01-01T00:08:00Z")["ready_for_review"])
    def test_future(self):
        self.assertFalse(gate(self.samples,"2026-01-01T00:04:00Z")["ready_for_review"])
    def test_unhealthy(self):
        self.classify.return_value = {"resilience_verified": False}
        self.assertFalse(gate(self.samples,self.now)["ready_for_review"])
    def test_duplicate(self):
        self.assertFalse(gate(self.samples[:1]+self.samples,self.now)["ready_for_review"])
    def test_naive(self):
        self.assertFalse(gate(self.samples,"2026-01-01T00:05:00")["ready_for_review"])
