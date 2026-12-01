"""AI-assisted synthetic regression cases; Python 3.10+."""
import unittest
from assure import assess
import json
from pathlib import Path

class FixtureTests(unittest.TestCase):
    def load(self, name):
        return json.loads((Path(__file__).parent / name).read_text())
    def test_healthy_fixture(self):
        self.assertEqual(assess(self.load("healthy.json")), {"restored": True, "blockers": []})
    def test_degraded_fixture(self):
        self.assertEqual(assess(self.load("degraded.json")), {"restored": False, "blockers": ["wan1: unavailable"]})
    def test_boundary(self):
        s = self.load("healthy.json")
        s["links"]["wan1"]["age_seconds"] = 120
        self.assertTrue(assess(s)["restored"])
        s["links"]["wan1"]["age_seconds"] = 120.01
        self.assertFalse(assess(s)["restored"])
    def test_unknown_probe(self):
        s = self.load("healthy.json")
        s["probes"]["dns"] = 1
        self.assertIn("dns: restoration unverified", assess(s)["blockers"])
    def test_stale_probe(self):
        s = self.load("healthy.json")
        s["probes"]["vpn"]["age_seconds"] = 121
        self.assertIn("vpn: missing or stale telemetry", assess(s)["blockers"])
    def test_malformed_snapshot(self):
        self.assertFalse(assess(None)["restored"])
    def test_malformed_link(self):
        s = self.load("healthy.json")
        s["links"]["wan2"] = None
        self.assertFalse(assess(s)["restored"])
    def test_malformed_probes(self):
        s = self.load("healthy.json")
        s["probes"] = []
        self.assertFalse(assess(s)["restored"])
if __name__ == "__main__":
    unittest.main()
