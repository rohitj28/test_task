"""AI-assisted synthetic reference; Python 3.10+, no cloud access."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from test_cab_readiness import fixture, NOW

SCRIPT = Path(__file__).with_name("cab_readiness.py")

class CabCliTests(unittest.TestCase):
    def invoke(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "evidence.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), str(path), NOW],
                                  capture_output=True, text=True, timeout=10)

    def test_clean(self):
        result = self.invoke(fixture())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["human_cab_approval_required"])

    def test_control_failure(self):
        data = fixture()
        data["governance"]["subscriptions"][0]["policy_compliant"] = False
        result = self.invoke(data)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(json.loads(result.stdout)["ready"])

    def test_invalid_hierarchy(self):
        data = fixture()
        del data["approved_parents"]
        result = self.invoke(data)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("approved_parents", result.stderr)

    def test_missing_arguments(self):
        result = subprocess.run([sys.executable, str(SCRIPT)],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

    def test_extra_argument(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "unused.json", NOW, "extra"],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Usage:", result.stderr)

    def test_malformed_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{", encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(path), NOW],
                                    capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.strip())

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "absent.json"
            result = subprocess.run([sys.executable, str(SCRIPT), str(path), NOW],
                                    capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.strip())

if __name__ == "__main__":
    unittest.main()
