"""AI-assisted synthetic regression tests; no Azure access."""
import unittest
from rbac_assurance import assess

class RbacTests(unittest.TestCase):
    def setUp(self):
        self.data = {"parents": {"root": None, "sub": "root", "other": "root"},
                     "target": "sub", "assignments": []}

    def add(self, scope="root", role="Owner", state="permanent", aid="a"):
        self.data["assignments"].append(dict(id=aid, scope=scope, role=role, state=state))

    def test_inherited_owner(self):
        self.add()
        self.assertEqual(assess(self.data), [{"id":"a","reason":"privileged permanent","inherited":True}])

    def test_direct_active(self):
        self.add("sub", state="active")
        self.assertFalse(assess(self.data)[0]["inherited"])

    def test_eligible(self):
        self.add(state="eligible")
        self.assertEqual(assess(self.data)[0]["reason"], "privileged eligible")

    def test_sibling_excluded(self):
        self.add("other")
        self.assertEqual(assess(self.data), [])

    def test_reader(self):
        self.add(role="Reader")
        self.assertEqual(assess(self.data), [])

    def test_custom_role(self):
        self.add(role="Custom")
        self.assertEqual(assess(self.data)[0]["reason"], "role requires manual review")

    def test_cycle(self):
        self.data["parents"]["root"] = "sub"
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_missing_parent(self):
        self.data["parents"]["sub"] = "missing"
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_duplicate(self):
        self.add()
        self.add()
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_unknown_state(self):
        self.add(state="unknown")
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_unknown_scope(self):
        self.add("missing")
        with self.assertRaises(ValueError):
            assess(self.data)

if __name__ == "__main__":
    unittest.main()
