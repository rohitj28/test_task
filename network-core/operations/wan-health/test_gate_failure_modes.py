"""AI-assisted synthetic CAB failure-mode tests; Python 3.10+.
Offline only. Run: python -m unittest test_gate_failure_modes
No live changes; rollback is removal of this test file via a normal revert.
"""
import unittest
from maintenance_gate import assess, REQUIRED

def fixture():
    return dict(start="2026-01-01T10:00:00+00:00", end="2026-01-01T11:00:00+00:00",
                now="2026-01-01T10:05:00+00:00", change_id="SYN-2",
                owner="operator", approver="reviewer", rollback="SYN-RB", approved=True,
                checks=[dict(name=k, observed="2026-01-01T10:05:00+00:00", passed=True) for k in REQUIRED])

class FailureModes(unittest.TestCase):
    def test_missing_dependency(self):
        d=fixture()
        d["checks"].pop()
        self.assertIn(REQUIRED[-1]+":missing", assess(d)["gaps"])
    def test_failed_dependency(self):
        d=fixture()
        d["checks"][0]["passed"]=False
        self.assertFalse(assess(d)["review_ready"])
    def test_future_evidence(self):
        d=fixture()
        d["checks"][0]["observed"]="2026-01-01T10:05:01+00:00"
        with self.assertRaises(ValueError):
            assess(d)
    def test_approval_not_boolean(self):
        d=fixture()
        d["approved"]=1
        with self.assertRaises(ValueError):
            assess(d)
    def test_window_end_exclusive(self):
        d=fixture()
        d["now"]=d["end"]
        for row in d["checks"]:
            row["observed"]=d["now"]
        self.assertIn("outside_window", assess(d)["gaps"])
    def test_missing_rollback(self):
        d=fixture()
        d["rollback"]=" "
        with self.assertRaises(ValueError):
            assess(d)

    def test_checks_not_list(self):
        d=fixture()
        d["checks"]={}
        with self.assertRaises(ValueError):
            assess(d)
    def test_health_not_boolean(self):
        for value in (1, "true", None):
            with self.subTest(value=value):
                d=fixture()
                d["checks"][0]["passed"]=value
                with self.assertRaises(ValueError):
                    assess(d)
    def test_check_not_mapping(self):
        d=fixture()
        d["checks"][0]="healthy"
        with self.assertRaises(ValueError):
            assess(d)

    def test_utc_z_compatibility(self):
        d=fixture()
        for key in ("start", "end", "now"):
            d[key]=d[key].replace("+00:00", "Z")
        for row in d["checks"]:
            row["observed"]=row["observed"].replace("+00:00", "Z")
        result=assess(d)
        self.assertTrue(result["review_ready"])
        self.assertFalse(result["automatic_authorization"])

    def test_invalid_timestamp_types(self):
        for value in (None, 123, [], "2026-01-01T10:05:00"):
            with self.subTest(value=value):
                d=fixture()
                d["now"]=value
                with self.assertRaises(ValueError):
                    assess(d)

    def test_invalid_check_names(self):
        for value in (None, [], 1):
            with self.subTest(value=value):
                d=fixture()
                d["checks"][0]["name"]=value
                with self.assertRaises(ValueError):
                    assess(d)

    def test_invalid_top_level(self):
        for value in (None, [], "invalid"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    assess(value)

if __name__ == "__main__":
    unittest.main()
