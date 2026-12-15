"""AI-assisted synthetic reference tests."""
import unittest
from unittest.mock import patch
import verify_regressions as runner

class RunnerTests(unittest.TestCase):
    @patch("verify_regressions.subprocess.run")
    def test_failure_propagates(self, run):
        run.return_value.returncode = 1
        self.assertEqual(runner.main(), 1)
        self.assertEqual(run.call_args.kwargs["cwd"], runner.ROOT)
        self.assertFalse(run.call_args.kwargs["check"])

    @patch("verify_regressions.subprocess.run")
    def test_success_propagates(self, run):
        run.return_value.returncode = 0
        self.assertEqual(runner.main(), 0)
