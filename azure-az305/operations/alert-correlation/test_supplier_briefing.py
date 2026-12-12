"""AI-assisted synthetic regression coverage."""
import unittest
from supplier_briefing import briefing

class BriefingTests(unittest.TestCase):
    def setUp(self):
        self.data = {"as_of":"2026-01-01T12:00:00Z","tickets":[]}
    def test_boundary(self):
        self.assertEqual(briefing(self.data,"2026-01-01T12:30:00Z")["evidence_status"],"fresh")
    def test_stale(self):
        result = briefing(self.data,"2026-01-01T12:30:01Z")
        self.assertEqual(result["next_action"],"refresh_export")
        self.assertFalse(result["closure_authorized"])
    def test_future(self):
        with self.assertRaises(ValueError):
            briefing(self.data,"2026-01-01T11:59:59Z")
    def test_threshold(self):
        for value in (0,-1,True,1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                briefing(self.data,self.data["as_of"],value)
    def test_escalation(self):
        self.data["tickets"] = [{"id":"SYN-1","opened_at":"2026-01-01T11:00:00Z",
                                 "next_update_due":"2026-01-01T12:00:00Z"}]
        result = briefing(self.data,self.data["as_of"])
        self.assertEqual(result["escalation_count"],1)
        self.assertEqual(result["next_action"],"review_escalations")
        self.assertFalse(result["closure_authorized"])
    def test_empty_not_clearance(self):
        result = briefing(self.data,self.data["as_of"])
        self.assertEqual(result["next_action"],"continue_monitoring")
        self.assertFalse(result["closure_authorized"])
