"""AI-assisted synthetic regression tests."""
import json
import unittest
from pathlib import Path
from service_state import classify

class ServiceTests(unittest.TestCase):
    def load(self, name="healthy.json"):
        return json.loads((Path(__file__).parent / name).read_text())
    def test_healthy(self):
        self.assertEqual(classify(self.load())["state"], "healthy")
    def test_backup_service(self):
        r = classify(self.load("degraded.json"))
        self.assertTrue(r["service_verified"])
        self.assertFalse(r["resilience_verified"])
        self.assertEqual(r["state"], "degraded")
    def test_stale_active(self):
        s = self.load()
        s["links"]["wan2"]["age_seconds"] = 121
        self.assertEqual(classify(s)["state"], "unverified")
    def test_stale_probe(self):
        s = self.load()
        s["probes"]["vpn"]["age_seconds"] = 121
        self.assertFalse(classify(s)["service_verified"])
    def test_malformed(self):
        self.assertEqual(classify(None)["state"], "unverified")
    def test_human_gate(self):
        self.assertTrue(classify(self.load())["closure_requires_human_review"])
