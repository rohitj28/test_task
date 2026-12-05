"""Synthetic regression cases for incident snapshots."""
import unittest
from open_incidents import assess_snapshot

class Snapshot(unittest.TestCase):
    def data(self):
        return dict(window_start="2026-01-01T00:00:00Z",
                    window_end="2026-01-01T01:00:00Z",
                    as_of="2026-01-01T00:30:00Z",
                    target_percent=99.9, evidence_complete=True,
                    incidents=[dict(id="SYN-1", start="2026-01-01T00:20:00Z",
                                    impact_confirmed=True)])
    def test_open(self):
        r=assess_snapshot(self.data())
        self.assertEqual(r["downtime_seconds"],600)
        self.assertEqual(r["status"],"unknown")
        self.assertTrue(r["provisional"])
    def test_complete(self):
        d=self.data(); d["as_of"]=d["window_end"]
        self.assertEqual(assess_snapshot(d)["downtime_seconds"],2400)
        self.assertEqual(assess_snapshot(d)["status"],"breached")
    def test_unverified_impact(self):
        d=self.data(); d["incidents"][0]["impact_confirmed"]=False
        r=assess_snapshot(d)
        self.assertEqual(r["downtime_seconds"],0)
        self.assertEqual(r["review_incidents"],["SYN-1"])
    def test_unverified_restoration(self):
        d=self.data(); d["as_of"]=d["window_end"]
        d["incidents"][0]["end"]="2026-01-01T00:25:00Z"
        self.assertEqual(assess_snapshot(d)["status"],"unknown")
    def test_verified_restoration(self):
        d=self.data(); d["as_of"]=d["window_end"]
        d["incidents"][0].update(end="2026-01-01T00:25:00Z",restoration_verified=True)
        self.assertEqual(assess_snapshot(d)["status"],"breached")
    def test_open_at_cutoff(self):
        d=self.data(); d["incidents"][0]["start"]=d["as_of"]
        r=assess_snapshot(d)
        self.assertEqual(r["downtime_seconds"],0)
        self.assertEqual(r["status"],"unknown")
    def test_future_end(self):
        d=self.data(); d["incidents"][0]["end"]=d["window_end"]
        with self.assertRaises(ValueError): assess_snapshot(d)

    def test_uncertain_impact_at_cutoff(self):
        d=self.data(); d["incidents"][0].update(start=d["as_of"],impact_confirmed=False)
        r=assess_snapshot(d)
        self.assertEqual(r["downtime_seconds"],0)
        self.assertEqual(r["review_incidents"],["SYN-1"])
        self.assertTrue(r["provisional"])
    def test_closed_zero_duration_rejected(self):
        d=self.data(); d["incidents"][0]["end"]=d["incidents"][0]["start"]
        with self.assertRaises(ValueError): assess_snapshot(d)
    def test_missing_evidence_complete_window(self):
        d=self.data(); d["as_of"]=d["window_end"]; d.pop("evidence_complete")
        r=assess_snapshot(d)
        self.assertEqual(r["status"],"unknown")
        self.assertTrue(r["provisional"])

if __name__ == "__main__": unittest.main()
