"""AI-assisted synthetic regression cases."""
import unittest
from hierarchy_gate import reconcile, review

class HierarchyTests(unittest.TestCase):
    def test_missing_parent(self):
        with self.assertRaises(ValueError):
            reconcile({"sub": "mg", "mg": None}, {"sub": None})

    def test_reparenting(self):
        with self.assertRaises(ValueError):
            reconcile({"sub": "mg", "mg": None}, {"sub": None, "mg": None})

    def test_cycle(self):
        with self.assertRaises(ValueError):
            reconcile({"mg": "mg"}, {"mg": "mg"})

    def test_inherited_owner(self):
        parents = {"sub": "mg", "mg": None}
        findings = review({"approved_parents": parents, "evidence": {
            "parents": parents, "target": "sub", "assignments": [
                {"id": "demo", "scope": "mg", "state": "eligible", "role": "Owner"}]}})
        self.assertTrue(findings[0]["inherited"])

    def test_clean(self):
        parents = {"sub": None}
        self.assertEqual(review({"approved_parents": parents, "evidence": {
            "parents": parents, "target": "sub", "assignments": []}}), [])
