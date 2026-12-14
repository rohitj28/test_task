"""AI-assisted synthetic regressions."""
import unittest
from copy import deepcopy
from restoration_snapshot import reconcile

class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = dict(as_of="2026-01-01T01:00:00+00:00",
            window_start="2026-01-01T00:00:00+00:00",
            window_end="2026-01-01T01:00:00+00:00", target_percent=99.9,
            evidence_complete=True, incidents=[dict(id="SYN-1",
            start="2026-01-01T00:30:00+00:00", impact_confirmed=True)])
        self.evidence = dict(incident_id="SYN-1", as_of=self.snapshot["as_of"],
            mitigation_at="2026-01-01T00:50:00+00:00", required_paths=["dns"],
            source_failure_domains={"a":"zone-a","b":"zone-b"},
            monitoring_fresh=True, owner_confirmed=True,
            probes=[dict(path="dns", source=s, ok=True,
                at=f"2026-01-01T00:{m}:30+00:00")
                for m in range(55,60) for s in ("a","b")])
    def test_wrong_incident(self):
        self.evidence["incident_id"] = "SYN-2"
        with self.assertRaises(ValueError):
            reconcile(self.snapshot,self.evidence,"SYN-1")
    def test_cutoff_mismatch(self):
        self.evidence["as_of"] = "2026-01-01T01:01:00+00:00"
        with self.assertRaises(ValueError):
            reconcile(self.snapshot,self.evidence,"SYN-1")
    def test_duplicate_incident(self):
        self.snapshot["incidents"] *= 2
        with self.assertRaises(ValueError):
            reconcile(self.snapshot,self.evidence,"SYN-1")
    def test_mitigation_before_impact(self):
        self.evidence["mitigation_at"] = "2026-01-01T00:20:00+00:00"
        with self.assertRaises(ValueError):
            reconcile(self.snapshot,self.evidence,"SYN-1")
    def test_hold(self):
        self.evidence["owner_confirmed"] = False
        result = reconcile(self.snapshot,self.evidence,"SYN-1")
        self.assertIsNone(result["candidate_unapproved"])
        self.assertFalse(result["closure_authorized"])
    def test_candidate_is_not_closure(self):
        original = deepcopy(self.snapshot)
        result = reconcile(self.snapshot,self.evidence,"SYN-1")
        self.assertEqual(result["gate"]["decision"],"eligible_for_manual_review")
        self.assertTrue(result["candidate_unapproved"]["provisional"])
        self.assertFalse(result["closure_authorized"])
        self.assertEqual(self.snapshot,original)
