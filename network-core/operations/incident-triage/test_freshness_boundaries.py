"""AI-assisted synthetic reference regression tests, Python 3.10+."""
import unittest
from restoration_freshness import assess_freshness, REQUIRED

class BoundaryTests(unittest.TestCase):
    def sample(self):
        return {"as_of": "2026-01-01T12:00:00Z", "restored_at": "2026-01-01T11:30:00Z", "evidence": {k: {"passed": True, "observed_at": "2026-01-01T12:45:00+01:00", "reference": "synthetic-" + k} for k in REQUIRED}}

    def test_offset_equivalence(self):
        self.assertTrue(assess_freshness(self.sample())["freshness_gate_passed"])

    def test_evidence_before_restoration(self):
        r = self.sample()
        r["evidence"]["routing"]["observed_at"] = "2026-01-01T11:29:59Z"
        self.assertIn("routing:outside_evidence_window", assess_freshness(r)["blockers"])

    def test_invalid_evidence_container(self):
        r = self.sample()
        r["evidence"] = []
        with self.assertRaises(ValueError):
            assess_freshness(r)

    def test_missing_timestamp(self):
        r = self.sample()
        del r["evidence"]["routing"]["observed_at"]
        self.assertIn("routing:invalid_timestamp", assess_freshness(r)["blockers"])

if __name__ == "__main__":
    unittest.main()
