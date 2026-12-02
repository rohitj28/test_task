"""Synthetic regression cases for executive reporting."""
import unittest
from executive_summary import summarize

def fixture():
    return dict(priority="P1", opened="2026-01-01T10:00:00Z",
                as_of="2026-01-01T10:10:00Z",
                owners=dict(commander="A", technical="B", communications="C", supplier="D"),
                supplier_required=False, confirmed_impact="Synthetic outage",
                next_action="Verify probes", unknowns="Cause unconfirmed",
                restoration_evidence=dict.fromkeys(("application", "routing", "redundancy",
                    "observation_window", "service_owner"), True))

class SummaryTests(unittest.TestCase):
    def test_candidate(self):
        self.assertTrue(summarize(fixture())["closure_review_candidate"])
    def test_missing_evidence(self):
        data = fixture()
        del data["restoration_evidence"]["routing"]
        self.assertFalse(summarize(data)["closure_review_candidate"])
    def test_string_not_evidence(self):
        data = fixture()
        data["restoration_evidence"]["application"] = "true"
        self.assertIn("application", summarize(data)["restoration_blockers"])
    def test_overdue_update(self):
        data = fixture()
        data["as_of"] = "2026-01-01T10:15:00Z"
        self.assertFalse(summarize(data)["closure_review_candidate"])
    def test_approval_always_required(self):
        self.assertTrue(summarize(fixture())["human_approval_required"])
    def test_numeric_owner(self):
        data = fixture()
        data["owners"]["commander"] = 123
        self.assertIn("missing owner: commander", summarize(data)["communication_blockers"])
    def test_blank_supplier_ticket(self):
        data = fixture()
        data.update(supplier_required=True, supplier_ticket=" ")
        self.assertIn("supplier ticket missing", summarize(data)["communication_blockers"])
    def test_invalid_evidence_container(self):
        data = fixture()
        data["restoration_evidence"] = []
        with self.assertRaises(ValueError):
            summarize(data)
