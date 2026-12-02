"""AI-assisted synthetic integration tests; Python 3.10+."""
import json
import unittest
from pathlib import Path
from stability import gate

class RestorationIntegration(unittest.TestCase):
    def setUp(self):
        self.samples = [{"timestamp": f"2026-01-01T00:0{i}:00Z",
                         "snapshot": self.fixture("healthy.json")} for i in range(6)]
        self.now = "2026-01-01T00:05:00Z"

    def fixture(self, name):
        return json.loads((Path(__file__).parent / name).read_text())

    def test_full_chain(self):
        self.assertTrue(gate(self.samples, self.now)["ready_for_review"])

    def test_backup_only(self):
        self.samples[2]["snapshot"] = self.fixture("degraded.json")
        self.assertFalse(gate(self.samples, self.now)["ready_for_review"])

    def test_stale_application(self):
        self.samples[3]["snapshot"]["probes"]["application"]["age_seconds"] = 121
        self.assertFalse(gate(self.samples, self.now)["ready_for_review"])

    def test_missing_dns(self):
        del self.samples[0]["snapshot"]["probes"]["dns"]
        self.assertFalse(gate(self.samples, self.now)["ready_for_review"])

    def test_human_approval(self):
        self.assertTrue(gate(self.samples, self.now)["human_approval_required"])
