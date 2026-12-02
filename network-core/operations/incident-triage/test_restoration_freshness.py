"""AI-assisted synthetic regression cases; Python 3.10+."""
import unittest
from copy import deepcopy
from restoration_freshness import assess_freshness, REQUIRED

def sample():
    return {"as_of":"2026-01-01T12:00:00Z","restored_at":"2026-01-01T11:30:00Z",
            "evidence":{k:{"passed":True,"observed_at":"2026-01-01T11:45:00Z",
                           "reference":"synthetic-"+k} for k in REQUIRED}}

class FreshnessTests(unittest.TestCase):
    def test_inclusive_boundaries(self):
        result=assess_freshness(sample())
        self.assertTrue(result["freshness_gate_passed"])
        self.assertTrue(result["human_approval_required"])

    def test_stale(self):
        r=sample()
        r["evidence"]["routing"]["observed_at"]="2026-01-01T11:44:59Z"
        self.assertIn("routing:outside_evidence_window",assess_freshness(r)["blockers"])

    def test_future(self):
        r=sample()
        r["evidence"]["routing"]["observed_at"]="2026-01-01T12:00:01Z"
        self.assertFalse(assess_freshness(r)["freshness_gate_passed"])

    def test_short_window(self):
        r=sample()
        r["restored_at"]="2026-01-01T11:31:00Z"
        self.assertIn("observation_window_incomplete",assess_freshness(r)["blockers"])

    def test_missing_and_non_boolean(self):
        r=sample()
        del r["evidence"]["application"]
        r["evidence"]["routing"]["passed"]=1
        self.assertEqual(assess_freshness(r)["blockers"],
                         ["application:missing_or_failed","routing:missing_or_failed"])

    def test_naive_timestamp(self):
        r=sample()
        r["evidence"]["routing"]["observed_at"]="2026-01-01T11:50:00"
        self.assertIn("routing:invalid_timestamp",assess_freshness(r)["blockers"])

    def test_blank_reference(self):
        r=sample()
        r["evidence"]["service_owner"]["reference"]=" "
        self.assertIn("service_owner:missing_reference",assess_freshness(r)["blockers"])

    def test_future_restoration(self):
        r=sample()
        r["restored_at"]="2026-01-01T12:01:00Z"
        with self.assertRaises(ValueError):
            assess_freshness(r)

if __name__=="__main__":
    unittest.main()
