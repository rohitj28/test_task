"""AI-assisted synthetic reference regression tests."""
import unittest
import json
from pathlib import Path
from rca_evidence import assess

class RCATests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(Path(__file__).with_name("rca_example.json").read_text())

    def test_complete(self):
        self.assertEqual(assess(self.record), {"review_ready": True, "gaps": [], "approval_required": True})

    def test_unknown_reference(self):
        self.record["hypothesis_evidence"] = ["unknown"]
        self.assertIn("unsubstantiated:hypothesis", assess(self.record)["gaps"])

    def test_missing_counterevidence(self):
        del self.record["counterevidence"]
        self.assertFalse(assess(self.record)["review_ready"])

    def test_missing_owner(self):
        del self.record["actions"][0]["owner"]
        self.assertIn("incomplete:action:0", assess(self.record)["gaps"])

    def test_invalid_evidence(self):
        self.record["evidence"] = []
        with self.assertRaises(ValueError):
            assess(self.record)

if __name__ == "__main__":
    unittest.main()
