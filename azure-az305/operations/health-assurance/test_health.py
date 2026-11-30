import unittest
from health import evaluate

class HealthTests(unittest.TestCase):
    def snapshot(self, state="healthy", observed="2026-01-01T12:00:00Z"):
        return {"as_of":"2026-01-01T12:05:00Z","resources":[{"id":"vm-demo","state":state,"observed_at":observed}]}
    def test_healthy(self):
        self.assertTrue(evaluate(self.snapshot())["restoration_candidate"])
    def test_stale(self):
        self.assertEqual(evaluate(self.snapshot(observed="2026-01-01T11:00:00Z"))["resources"][0]["status"],"unknown")
    def test_degraded(self):
        self.assertFalse(evaluate(self.snapshot("degraded"))["restoration_candidate"])
    def test_empty(self):
        s=self.snapshot(); s["resources"]=[]
        self.assertFalse(evaluate(s)["restoration_candidate"])
    def test_duplicate(self):
        s=self.snapshot(); s["resources"]*=2
        with self.assertRaises(ValueError): evaluate(s)
    def test_future(self):
        with self.assertRaises(ValueError): evaluate(self.snapshot(observed="2026-01-01T13:00:00Z"))
    def test_unavailable(self):
        self.assertFalse(evaluate(self.snapshot("unavailable"))["restoration_candidate"])
