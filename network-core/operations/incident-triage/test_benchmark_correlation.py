"""AI-assisted synthetic reference; offline benchmark regression."""
import unittest
from unittest.mock import patch
from benchmark_correlation import snapshot, measure


class BenchmarkTests(unittest.TestCase):
    def test_invalid_counts(self):
        for count in (-1, 10001, True, 1.5, "1", None):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    snapshot(count)

    def test_deterministic_snapshot(self):
        self.assertEqual(snapshot(80, 7), snapshot(80, 7))
        self.assertNotEqual(snapshot(80, 7), snapshot(80, 8))

    def test_upper_bound_unique_ids(self):
        events = snapshot(10000)
        self.assertEqual(len(events), 10000)
        self.assertEqual(len({e["id"] for e in events}), 10000)

    def test_empty_measurement(self):
        result = measure(0)
        self.assertEqual(result["events"], 0)
        self.assertEqual(result["candidate_pairs"], 0)
        self.assertEqual(result["reference_sample"], 0)
        self.assertGreaterEqual(result["elapsed_seconds"], 0)

    def test_reference_sample_bound(self):
        result = measure(201)
        self.assertEqual(result["events"], 201)
        self.assertEqual(result["reference_sample"], 200)

    def test_cross_sample_boundary(self):
        events = [{"id": str(i), "node": "app",
                   "time": "2026-01-01T00:00:00+00:00"} for i in range(200)]
        events.append({"id": "200", "node": "wan",
                       "time": "2026-01-01T00:00:00+00:00"})
        with patch("benchmark_correlation.snapshot", return_value=events):
            self.assertEqual(measure(201)["candidate_pairs"], 200)
            broken = {e["id"]: [] for e in events}
            with patch("benchmark_correlation.correlate", return_value=broken):
                with self.assertRaisesRegex(RuntimeError, "reference mismatch"):
                    measure(201)

    def test_tail_target_is_validated(self):
        events = [{"id": str(i), "node": "wan",
                   "time": "2026-01-01T00:00:00+00:00"} for i in range(200)]
        events.append({"id": "200", "node": "app",
                       "time": "2026-01-01T00:00:00+00:00"})
        with patch("benchmark_correlation.snapshot", return_value=events):
            self.assertEqual(measure(201)["candidate_pairs"], 200)
            with patch("benchmark_correlation.correlate",
                       return_value={e["id"]: [] for e in events}):
                with self.assertRaisesRegex(RuntimeError, "reference mismatch"):
                    measure(201)

    def test_mismatch_quarantines_results(self):
        with patch("benchmark_correlation.reference", return_value={}):
            with self.assertRaisesRegex(RuntimeError, "reference mismatch"):
                measure(1)


if __name__ == "__main__":
    unittest.main()
