"""AI-assisted synthetic regression cases."""
import unittest
from copy import deepcopy
from communications import assess

BASE = dict(as_of="2026-01-01T10:14:00Z", opened="2026-01-01T10:00:00Z",
            priority="P1", owners=dict(commander="A", technical="B",
            communications="C", supplier="D"), supplier_required=True,
            supplier_ticket="LAB-1", confirmed_impact="Two synthetic sites",
            next_action="Verify carrier", unknowns="Cause unconfirmed")

class CommunicationsTests(unittest.TestCase):
    def check(self, **changes):
        data = deepcopy(BASE)
        data.update(changes)
        return assess(data)

    def test_ready(self):
        result = self.check()
        self.assertTrue(result["review_ready"])
        self.assertTrue(result["human_approval_required"])

    def test_boundary(self):
        self.assertIn("stakeholder update due", self.check(as_of="2026-01-01T10:15:00Z")["blockers"])

    def test_p2(self):
        self.assertTrue(self.check(priority="P2", as_of="2026-01-01T10:29:00Z")["review_ready"])

    def test_supplier(self):
        self.assertIn("supplier ticket missing", self.check(supplier_ticket="")["blockers"])

    def test_owner(self):
        self.assertIn("missing owner: commander", self.check(owners={})["blockers"])

    def test_unknowns(self):
        self.assertIn("missing unknowns", self.check(unknowns="")["blockers"])

    def test_future_update(self):
        with self.assertRaises(ValueError):
            self.check(last_update="2026-01-01T11:00:00Z")

    def test_naive_timestamp(self):
        with self.assertRaises(ValueError):
            self.check(as_of="2026-01-01T10:14:00")

    def test_supplier_boolean(self):
        with self.assertRaises(ValueError):
            self.check(supplier_required="false")

if __name__ == "__main__":
    unittest.main()
