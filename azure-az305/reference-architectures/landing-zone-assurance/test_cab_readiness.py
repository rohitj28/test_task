"""AI-assisted synthetic integration regression tests; Python 3.10+."""
import unittest
from cab_readiness import readiness

NOW = "2026-12-01T12:00:00Z"

def fixture():
    return {
        "governance": {
            "required_management_group": "corp",
            "expected_subscriptions": ["demo-a"],
            "subscriptions": [{
                "id": "demo-a", "management_group": "corp",
                "policy_compliant": True, "activity_log_export": True,
                "standing_owner": False, "observed_at": NOW
            }]
        },
        "approved_parents": {"demo-a": "corp", "corp": None},
        "rbac": {"demo-a": {
            "target": "demo-a", "observed_at": NOW,
            "parents": {"demo-a": "corp", "corp": None},
            "assignments": []
        }}
    }

class CabTests(unittest.TestCase):
    def test_clean_requires_human(self):
        result = readiness(fixture(), NOW)
        self.assertTrue(result["ready"])
        self.assertTrue(result["human_cab_approval_required"])

    def test_missing_inventory(self):
        data = fixture()
        data["rbac"] = {}
        with self.assertRaises(ValueError):
            readiness(data, NOW)

    def test_target_mismatch(self):
        data = fixture()
        data["rbac"]["demo-a"]["target"] = "other"
        with self.assertRaises(ValueError):
            readiness(data, NOW)

    def test_inherited_owner(self):
        data = fixture()
        data["rbac"]["demo-a"]["assignments"] = [
            {"id": "synthetic-1", "scope": "corp", "role": "Owner", "state": "permanent"}
        ]
        result = readiness(data, NOW)
        self.assertFalse(result["ready"])
        self.assertTrue(result["findings"][0]["detail"]["inherited"])

    def test_stale_and_future(self):
        for stamp in ("2026-12-01T11:44:59Z", "2026-12-01T12:00:01Z"):
            with self.subTest(stamp=stamp):
                data = fixture()
                data["rbac"]["demo-a"]["observed_at"] = stamp
                self.assertFalse(readiness(data, NOW)["ready"])

    def test_boundary(self):
        data = fixture()
        data["rbac"]["demo-a"]["observed_at"] = "2026-12-01T11:45:00Z"
        self.assertTrue(readiness(data, NOW)["ready"])

    def test_governance_failure(self):
        data = fixture()
        data["governance"]["subscriptions"][0]["policy_compliant"] = False
        self.assertFalse(readiness(data, NOW)["ready"])

    def test_cycle(self):
        data = fixture()
        data["rbac"]["demo-a"]["parents"]["corp"] = "demo-a"
        with self.assertRaises(ValueError):
            readiness(data, NOW)

    def test_missing_approved_inventory(self):
        data = fixture()
        del data["approved_parents"]
        with self.assertRaises(KeyError):
            readiness(data, NOW)

    def test_hidden_ancestor(self):
        data = fixture()
        data["approved_parents"]["corp"] = "root"
        data["approved_parents"]["root"] = None
        with self.assertRaises(ValueError):
            readiness(data, NOW)

    def test_governance_hierarchy_disagreement(self):
        data = fixture()
        data["approved_parents"]["demo-a"] = None
        data["rbac"]["demo-a"]["parents"]["demo-a"] = None
        with self.assertRaises(ValueError):
            readiness(data, NOW)

if __name__ == "__main__":
    unittest.main()
