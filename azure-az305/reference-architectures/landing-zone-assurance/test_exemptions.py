"""AI-assisted synthetic regression cases."""
import unittest
from exemptions import assess_exemptions

class ExemptionTests(unittest.TestCase):
    def setUp(self):
        self.now = "2026-12-02T01:00:00Z"
        self.item = dict(id="demo-ex", approved=True, ticket="CAB-DEMO", category="Waiver", expires_at="2026-12-03T01:00:00Z")
        self.sub = dict(id="demo", management_group="corp", policy_compliant=True, activity_log_export=True, standing_owner=False, observed_at=self.now, exemption_inventory_complete=True, policy_exemptions=[self.item])
        self.data = dict(required_management_group="corp", expected_subscriptions=["demo"], subscriptions=[self.sub])
    def controls(self):
        return {f["control"] for f in assess_exemptions(self.data, self.now)["findings"]}
    def test_clean(self):
        self.assertEqual(self.controls(), set())
    def test_expiry_boundary(self):
        self.item["expires_at"] = self.now
        self.assertIn("exemption_expired", self.controls())
    def test_missing_expiry(self):
        del self.item["expires_at"]
        self.assertIn("exemption_expiry_invalid", self.controls())
    def test_unapproved(self):
        self.item["approved"] = 1
        self.assertIn("exemption_approval", self.controls())
    def test_duplicate(self):
        self.sub["policy_exemptions"].append(self.item)
        self.assertIn("invalid_or_duplicate_exemption", self.controls())
    def test_incomplete(self):
        self.sub["exemption_inventory_complete"] = False
        self.assertIn("exemption_inventory_incomplete", self.controls())
    def test_preserves_baseline(self):
        self.sub["standing_owner"] = True
        self.assertIn("standing_owner", self.controls())
    def test_empty_complete(self):
        self.sub["policy_exemptions"] = []
        self.assertEqual(self.controls(), set())
