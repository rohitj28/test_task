"""AI-assisted synthetic regression: timezone and boundary assurance."""
import unittest
from sla import assess
from open_incidents import assess_snapshot

class Boundaries(unittest.TestCase):
    def data(self):
        return dict(window_start="2026-01-01T00:00:00Z",
                    window_end="2026-01-01T01:00:00Z",
                    target_percent=99.9, evidence_complete=True, outages=[])

    def test_offset_equivalence(self):
        d = self.data()
        d["outages"] = [dict(start="2026-01-01T01:10:00+01:00",
                             end="2026-01-01T01:20:00+01:00")]
        self.assertEqual(assess(d)["downtime_seconds"], 600)

    def test_adjacent_intervals(self):
        d = self.data()
        d["outages"] = [dict(start="2026-01-01T00:10:00Z", end="2026-01-01T00:20:00Z"),
                        dict(start="2026-01-01T00:20:00Z", end="2026-01-01T00:30:00Z")]
        self.assertEqual(assess(d)["downtime_seconds"], 1200)

    def test_outside_window(self):
        d = self.data()
        d["outages"] = [dict(start="2026-01-01T01:00:00Z", end="2026-01-01T02:00:00Z")]
        self.assertEqual(assess(d)["downtime_seconds"], 0)

    def test_cutoff_after_window(self):
        d = self.data()
        d.update(as_of="2026-01-01T02:00:00Z",
                 incidents=[dict(id="SYN-2", start="2026-01-01T00:30:00Z",
                                 impact_confirmed=True)])
        r = assess_snapshot(d)
        self.assertEqual(r["downtime_seconds"], 1800)
        self.assertFalse(r["provisional"])
        self.assertEqual(r["status"], "breached")

if __name__ == "__main__":
    unittest.main()
