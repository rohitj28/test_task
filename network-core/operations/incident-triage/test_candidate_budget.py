"""AI-assisted synthetic regression; Python 3.10+, no live systems."""
import unittest
from alert_correlation import correlate


def snapshot(n, m):
    return [dict(id=f"u{i}", node="wan", time="2026-01-01T00:00:00Z")
            for i in range(n)] + [
        dict(id=f"d{i}", node="app", time="2026-01-01T00:00:00Z")
        for i in range(m)]


class CandidateBudgetTests(unittest.TestCase):
    def test_exact_limit(self):
        result = correlate(snapshot(3, 4), {"app": ["wan"]}, max_candidate_pairs=12)
        self.assertEqual(sum(map(len, result.values())), 12)

    def test_one_over(self):
        with self.assertRaisesRegex(ValueError, "candidate pair budget exceeded"):
            correlate(snapshot(3, 4), {"app": ["wan"]}, max_candidate_pairs=11)

    def test_zero_budget(self):
        self.assertEqual(correlate(snapshot(1, 1), {}, max_candidate_pairs=0),
                         {"u0": [], "d0": []})
        with self.assertRaisesRegex(ValueError, "candidate pair budget exceeded"):
            correlate(snapshot(1, 1), {"app": ["wan"]}, max_candidate_pairs=0)

    def test_invalid_budget(self):
        for budget in (-1, True, 1.5, "1", None):
            with self.subTest(budget=budget):
                with self.assertRaisesRegex(ValueError, "invalid candidate pair budget"):
                    correlate([], {}, max_candidate_pairs=budget)

    def test_duplicate_dependencies(self):
        result = correlate(snapshot(2, 2), {"app": ["wan", "wan", "app"]},
                           max_candidate_pairs=4)
        self.assertEqual(sum(map(len, result.values())), 4)

    def test_dense_default_rejection(self):
        with self.assertRaisesRegex(ValueError, "candidate pair budget exceeded"):
            correlate(snapshot(317, 317), {"app": ["wan"]})


if __name__ == "__main__":
    unittest.main()
