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


    def test_each_required_field_missing(self):
        for key in fixture():
            with self.subTest(key=key):
                d=fixture()
                del d[key]
                with self.assertRaisesRegex(ValueError, "missing evidence fields: " + key):
                    assess(d)

    def test_missing_observation(self):
        d=fixture()
        del d["checks"][0]["observed"]
        with self.assertRaisesRegex(ValueError, "missing observed timestamp: " + REQUIRED[0]):
            assess(d)

    def test_freshness_boundary(self):
        d=fixture()
        d["checks"][0]["observed"]="2026-01-01T10:00:00+00:00"
        self.assertTrue(assess(d)["review_ready"])
        d["checks"][0]["observed"]="2026-01-01T09:59:59+00:00"
        self.assertIn(REQUIRED[0]+":failed_or_stale", assess(d)["gaps"])

    def test_cli_contract(self):
        import json
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        script=Path(__file__).with_name("maintenance_gate.py")
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"synthetic.json"
            for expected in (0, 1, 2):
                with self.subTest(exit_code=expected):
                    d=fixture()
                    if expected == 1:
                        d["approved"]=False
                    elif expected == 2:
                        del d["checks"]
                    path.write_text(json.dumps(d), encoding="utf-8")
                    run=subprocess.run([sys.executable, str(script), str(path)],
                                       capture_output=True, text=True, timeout=10)
                    self.assertEqual(run.returncode, expected, run.stderr)
                    output=json.loads(run.stdout)
                    if expected == 2:
                        self.assertIn("error", output)
                    else:
                        self.assertIs(output["review_ready"], expected == 0)
                        self.assertIs(output["automatic_authorization"], False)

    def test_duplicate_check_rejected(self):
        d=fixture()
        d["checks"].append(dict(d["checks"][0]))
        with self.assertRaisesRegex(ValueError, "unexpected or duplicate check"):
            assess(d)

    def test_independent_review_normalized(self):
        d=fixture()
        d["approver"]=" OPERATOR "
        self.assertIn("independent_review_required", assess(d)["gaps"])

    def test_invalid_window_rejected(self):
        d=fixture()
        d["end"]=d["start"]
        with self.assertRaisesRegex(ValueError, "invalid window"):
            assess(d)


    def test_diagnostic_matrix(self):
        for passed, age, failed, stale in (
            (True, 0, False, False), (True, 300, False, False),
            (False, 0, True, False), (True, 301, False, True),
            (False, 301, True, True),
        ):
            with self.subTest(passed=passed, age=age):
                from datetime import datetime, timedelta
                d=fixture()
                row=d["checks"][0]
                row["passed"]=passed
                row["observed"]=(datetime.fromisoformat(d["now"])-timedelta(seconds=age)).isoformat()
                result=assess(d)
                expected=[dict(check=REQUIRED[0], failed=failed, stale=stale, age_seconds=age)] if failed or stale else []
                self.assertEqual(result["diagnostics"], expected)
                self.assertIs(result["review_ready"], not (failed or stale))
                self.assertIs(result["automatic_authorization"], False)

    def test_multiple_diagnostics_and_missing_evidence(self):
        d=fixture()
        d["checks"][0]["passed"]=False
        d["checks"][1]["observed"]="2026-01-01T09:59:59+00:00"
        d["checks"].pop()
        result=assess(d)
        self.assertEqual(result["diagnostics"], [
            dict(check=REQUIRED[0], failed=True, stale=False, age_seconds=0),
            dict(check=REQUIRED[1], failed=False, stale=True, age_seconds=301)])
        self.assertIn(REQUIRED[2]+":missing", result["gaps"])
        self.assertFalse(result["review_ready"])

if __name__ == "__main__":
    unittest.main()
