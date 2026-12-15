import unittest
from supplier_ticket_batch import assess
class BatchTests(unittest.TestCase):
    def test_batch(self):
        base = dict(ticket="SYN-1", owner="a", escalation_owner="b", opened_at="2026-12-04T09:00:00Z", assessed_at="2026-12-04T09:01:00Z", ack_minutes=15, update_minutes=30)
        self.assertFalse(assess([base])["escalation_required"])
        self.assertTrue(assess([base, base])["escalation_required"])
        self.assertEqual(len(assess([base, {}])["tickets"]), 1)
        self.assertTrue(assess([dict(base, assessed_at="2026-12-04T10:00:00Z")])["escalation_required"])
    def test_empty(self):
        with self.assertRaises(ValueError):
            assess([])
