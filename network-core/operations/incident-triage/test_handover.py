import json
import unittest
from pathlib import Path
from handover import assess

class HandoverTests(unittest.TestCase):
    def setUp(self):
        self.r = json.loads(Path(__file__).with_name("handover-example.json").read_text())

    def test_candidate(self):
        self.assertTrue(assess(self.r)["handover_candidate"])

    def test_missing_acceptance(self):
        self.r["accepted_at"] = None
        self.assertIn("acceptance_missing", assess(self.r)["blockers"])

    def test_future_acceptance(self):
        self.r["accepted_at"] = "2026-12-04T10:01:00Z"
        with self.assertRaises(ValueError):
            assess(self.r)

    def test_due_boundary(self):
        self.r["next_update_due"] = self.r["assessed_at"]
        self.assertIn("update_due", assess(self.r)["blockers"])

    def test_missing_owner(self):
        self.r["incoming_owner"] = " "
        self.assertFalse(assess(self.r)["handover_candidate"])

    def test_unreviewed_actions(self):
        self.r["open_actions_reviewed"] = 1
        self.assertIn("actions_not_reviewed", assess(self.r)["blockers"])

    def test_same_owner(self):
        self.r["incoming_owner"] = " SHIFT-A "
        self.assertIn("same_owner", assess(self.r)["blockers"])

    def test_missing_register(self):
        del self.r["open_actions"]
        self.assertIn("action_register_missing", assess(self.r)["blockers"])

    def test_duplicate_action(self):
        self.r["open_actions"].append(dict(self.r["open_actions"][0]))
        self.assertIn("duplicate_action", assess(self.r)["blockers"])

    def test_overdue_action(self):
        self.r["open_actions"][0]["due_at"] = self.r["assessed_at"]
        self.assertIn("action_overdue", assess(self.r)["blockers"])

    def test_unowned_action(self):
        self.r["open_actions"][0]["owner"] = ""
        self.assertIn("invalid_action", assess(self.r)["blockers"])

    def test_invalid_action_deadlines(self):
        for value in (None, 123, "invalid", "2026-12-04T10:10:00"):
            with self.subTest(value=value):
                self.r["open_actions"][0]["due_at"] = value
                result = assess(self.r)
                self.assertFalse(result["handover_candidate"])
                self.assertIn("invalid_action_deadline", result["blockers"])

    def test_equivalent_offset_deadline(self):
        self.r["open_actions"][0]["due_at"] = "2026-12-04T11:00:00+01:00"
        self.assertIn("action_overdue", assess(self.r)["blockers"])
