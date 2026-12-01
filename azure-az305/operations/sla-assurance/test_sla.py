import unittest
from sla import assess

class SLA(unittest.TestCase):
    def data(self):
        return dict(window_start="2026-01-01T00:00:00Z", window_end="2026-01-01T01:00:00Z",
                    target_percent=99.9, evidence_complete=True, outages=[])
    def test_healthy(self):
        self.assertEqual(assess(self.data())["status"], "met")
    def test_unknown(self):
        d=self.data(); d["evidence_complete"]=False
        self.assertEqual(assess(d)["status"], "unknown")
    def test_overlap(self):
        d=self.data(); d["outages"]=[dict(start="2026-01-01T00:00:00Z",end="2026-01-01T00:10:00Z"),dict(start="2026-01-01T00:05:00Z",end="2026-01-01T00:15:00Z")]
        self.assertEqual(assess(d)["downtime_seconds"],900)
        self.assertEqual(assess(d)["status"],"breached")
    def test_clipping(self):
        d=self.data(); d["outages"]=[dict(start="2025-12-31T23:55:00Z",end="2026-01-01T00:05:00Z")]
        self.assertEqual(assess(d)["downtime_seconds"],300)
    def test_invalid_window(self):
        d=self.data(); d["window_end"]=d["window_start"]
        with self.assertRaises(ValueError): assess(d)
    def test_naive_timestamp(self):
        d=self.data(); d["window_start"]="2026-01-01T00:00:00"
        with self.assertRaises(ValueError): assess(d)
if __name__ == "__main__": unittest.main()
