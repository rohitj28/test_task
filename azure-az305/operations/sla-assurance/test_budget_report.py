"""AI-assisted synthetic regression reference."""
import unittest
from budget_report import report

class ReportTests(unittest.TestCase):
    def fixture(self):
        return dict(window_start="2026-01-01T00:00:00Z",
                    window_end="2026-01-01T01:00:00Z",
                    target_percent=99, evidence_complete=True, outages=[])

    def test_healthy(self):
        r = report(self.fixture())
        self.assertEqual(r["recommended_action"], "continue_monitoring")
        self.assertFalse(r["change_authorized"])

    def test_missing_evidence(self):
        d = self.fixture()
        d["evidence_complete"] = False
        r = report(d)
        self.assertTrue(r["provisional"])
        self.assertEqual(r["recommended_action"], "review_evidence")

    def test_breach(self):
        d = self.fixture()
        d["outages"] = [dict(start=d["window_start"], end="2026-01-01T00:01:00Z")]
        r = report(d)
        self.assertEqual(r["recommended_action"], "escalate_service_owner")
        self.assertFalse(r["change_authorized"])
