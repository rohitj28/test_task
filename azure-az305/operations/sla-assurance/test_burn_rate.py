"""AI-assisted synthetic regression tests."""
import unittest
from burn_rate import evaluate

class BurnRateTests(unittest.TestCase):
    def fixture(self):
        return dict(as_of="2026-01-01T01:00:00Z", target_percent=99.9,
                    coverage={"5": True, "60": True}, outages=[])

    def test_healthy(self):
        self.assertEqual(evaluate(self.fixture())["action"], "monitor")

    def test_sustained(self):
        d = self.fixture()
        d["outages"] = [{"start":"2026-01-01T00:55:00Z","end":d["as_of"]}]
        r = evaluate(d)
        self.assertEqual(r["action"], "page_service_owner")
        self.assertFalse(r["change_authorized"])

    def test_transient(self):
        d = self.fixture()
        d["outages"] = [{"start":"2026-01-01T00:59:55Z","end":d["as_of"]}]
        self.assertEqual(evaluate(d)["action"], "monitor")

    def test_missing_evidence(self):
        d = self.fixture()
        d["coverage"]["5"] = False
        self.assertEqual(evaluate(d)["action"], "review_evidence")

    def test_invalid_target(self):
        d = self.fixture()
        d["target_percent"] = 100
        with self.assertRaises(ValueError):
            evaluate(d)
