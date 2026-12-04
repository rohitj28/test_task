"""AI-assisted synthetic reference; Python 3.10+, no cloud access."""
import contextlib
import io
import json
import unittest
from unittest.mock import patch
import run_offline_checks

class RunnerTests(unittest.TestCase):
    def check(self, method, expected, count=1):
        class Sample(unittest.TestCase):
            def runTest(self):
                method(self)
        suite = unittest.TestSuite([Sample()] if count else [])
        output = io.StringIO()
        with patch.object(unittest.defaultTestLoader, "discover", return_value=suite):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(io.StringIO()):
                code = run_offline_checks.main()
        report = json.loads(output.getvalue())
        self.assertEqual(code, expected)
        self.assertEqual(report["passed"], expected == 0)
        self.assertEqual(report["tests_run"], count)
        self.assertTrue(report["human_cab_approval_required"])
        return report

    def test_pass(self):
        self.check(lambda case: None, 0)

    def test_empty(self):
        self.check(lambda case: None, 1, 0)

    def test_failure(self):
        self.assertEqual(self.check(lambda case: case.fail("synthetic"), 1)["failures"], 1)

    def test_skip(self):
        self.assertEqual(self.check(lambda case: case.skipTest("synthetic"), 1)["skipped"], 1)

    def test_expected_failure(self):
        @unittest.expectedFailure
        def failing(case):
            case.fail("synthetic")
        self.check_decorated(failing, "expected_failures")

    def test_unexpected_success(self):
        @unittest.expectedFailure
        def passing(case):
            pass
        self.check_decorated(passing, "unexpected_successes")

    def check_decorated(self, method, field):
        class Sample(unittest.TestCase):
            runTest = method
        output = io.StringIO()
        with patch.object(unittest.defaultTestLoader, "discover",
                          return_value=unittest.TestSuite([Sample()])):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(io.StringIO()):
                code = run_offline_checks.main()
        report = json.loads(output.getvalue())
        self.assertEqual(code, 1)
        self.assertEqual(report[field], 1)
        self.assertFalse(report["passed"])
        self.assertTrue(report["human_cab_approval_required"])

    def test_error(self):
        def broken(case):
            raise ValueError("synthetic")
        self.assertEqual(self.check(broken, 1)["errors"], 1)

if __name__ == "__main__":
    unittest.main()
