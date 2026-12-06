"""AI-assisted synthetic regression coverage, Python 3.10+."""
import unittest
from burn_rate import evaluate

class BurnBoundaries(unittest.TestCase):
    def test_overlap_and_future_clipping(self):
        d = dict(as_of="2026-01-01T01:00:00Z", target_percent=99.9,
                 coverage={"5": True, "60": True}, outages=[
                     {"start":"2026-01-01T00:58:00Z","end":"2026-01-01T01:02:00Z"},
                     {"start":"2026-01-01T00:59:00Z","end":"2026-01-01T01:00:00Z"}])
        r = evaluate(d)
        self.assertEqual(r["windows"]["5"]["consumed_seconds"], 120)
        self.assertEqual(r["windows"]["60"]["consumed_seconds"], 120)
        self.assertEqual(r["action"], "page_service_owner")

    def test_missing_long_window(self):
        d = dict(as_of="2026-01-01T01:00:00Z", target_percent=99.9,
                 coverage={"5": True}, outages=[])
        self.assertEqual(evaluate(d)["action"], "review_evidence")

    def test_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(dict(as_of="2026-01-01T01:00:00", target_percent=99.9))
