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

    def test_mismatch_quarantines_results(self):
        with patch("benchmark_correlation.reference", return_value={}):
            with self.assertRaisesRegex(RuntimeError, "reference mismatch"):
                measure(1)


if __name__ == "__main__":
    unittest.main()
