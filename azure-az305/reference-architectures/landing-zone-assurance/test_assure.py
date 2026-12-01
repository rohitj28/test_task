"""Synthetic regression cases; no Azure calls."""
import unittest
from assure import assess

class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.data = {"required_management_group": "corp", "expected_subscriptions": ["demo"], "subscriptions": [{"id": "demo", "management_group": "corp", "policy_compliant": True, "activity_log_export": True, "standing_owner": False}]}

    def test_clean(self):
        self.assertTrue(assess(self.data)["ready"])

    def test_missing_subscription(self):
        self.data["subscriptions"] = []
        self.assertEqual(assess(self.data)["findings"][0]["control"], "missing_inventory")

    def test_missing_evidence(self):
        del self.data["subscriptions"][0]["activity_log_export"]
        self.assertFalse(assess(self.data)["ready"])

    def test_wrong_type(self):
        self.data["subscriptions"][0]["policy_compliant"] = 1
        self.assertFalse(assess(self.data)["ready"])

    def test_standing_owner(self):
        self.data["subscriptions"][0]["standing_owner"] = True
        self.assertFalse(assess(self.data)["ready"])

    def test_duplicate(self):
        self.data["subscriptions"] *= 2
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_unexpected(self):
        self.data["subscriptions"].append(dict(self.data["subscriptions"][0], id="other"))
        self.assertFalse(assess(self.data)["ready"])

    def test_duplicate_expected(self):
        self.data["expected_subscriptions"] *= 2
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_invalid_id(self):
        self.data["subscriptions"][0]["id"] = 42
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_invalid_group(self):
        self.data["required_management_group"] = ""
        with self.assertRaises(ValueError):
            assess(self.data)

if __name__ == "__main__":
    unittest.main()
