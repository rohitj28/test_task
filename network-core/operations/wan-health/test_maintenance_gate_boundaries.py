"""AI-assisted synthetic change-window boundary regressions; Python 3.10+."""
import unittest
from maintenance_gate import assess, REQUIRED

def fixture():
    return dict(start="2026-01-01T10:00:00+00:00", end="2026-01-01T11:00:00+00:00",
                now="2026-01-01T10:05:00+00:00", change_id="SYN-1",
                owner="operator", approver="reviewer", rollback="SYN-RB", approved=True,
                checks=[dict(name=k, observed="2026-01-01T10:00:00+00:00", passed=True) for k in REQUIRED])

class Boundaries(unittest.TestCase):
    def test_exact_freshness_limit(self):
        self.assertTrue(assess(fixture())["review_ready"])
    def test_one_second_stale(self):
        d=fixture()
        d["checks"][0]["observed"]="2026-01-01T09:59:59+00:00"
        self.assertFalse(assess(d)["review_ready"])
    def test_timezone_equivalence(self):
        d=fixture()
        d["checks"][0]["observed"]="2026-01-01T11:00:00+01:00"
        self.assertTrue(assess(d)["review_ready"])
    def test_normalized_self_approval(self):
        d=fixture()
        d["approver"]=" OPERATOR "
        self.assertIn("independent_review_required", assess(d)["gaps"])
    def test_no_automatic_authorization(self):
        self.assertIs(assess(fixture())["automatic_authorization"], False)
    def test_duplicate_probe(self):
        d=fixture()
        d["checks"].append(d["checks"][0].copy())
        with self.assertRaises(ValueError):
            assess(d)

if __name__ == "__main__":
    unittest.main()
