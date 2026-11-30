import unittest
from inventory import reconcile

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = {"as_of": "2026-01-01T12:05:00Z",
            "resources": [{"id": "vm-demo", "state": "healthy",
                           "observed_at": "2026-01-01T12:00:00Z"}]}
    def test_complete(self):
        self.assertTrue(reconcile(self.snapshot, ["vm-demo"])["restoration_candidate"])
    def test_missing(self):
        r = reconcile(self.snapshot, ["vm-demo", "db-demo"])
        self.assertEqual(r["missing"], ["db-demo"])
        self.assertFalse(r["restoration_candidate"])
    def test_unexpected(self):
        r = reconcile(self.snapshot, ["db-demo"])
        self.assertEqual(r["unexpected"], ["vm-demo"])
        self.assertFalse(r["restoration_candidate"])
    def test_empty_inventory(self):
        with self.assertRaises(ValueError):
            reconcile(self.snapshot, [])
    def test_duplicate_inventory(self):
        with self.assertRaises(ValueError):
            reconcile(self.snapshot, ["vm-demo", "vm-demo"])
    def test_stale(self):
        self.snapshot["resources"][0]["observed_at"] = "2026-01-01T11:00:00Z"
        self.assertFalse(reconcile(self.snapshot, ["vm-demo"])["restoration_candidate"])
