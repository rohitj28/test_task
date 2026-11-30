import unittest
from copy import deepcopy
from audit import audit

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.intent = {"blue": {"prefixes": ["192.0.2.0/24"], "imports": ["65000:1"], "exports": ["65000:1"]}}
        self.actual = deepcopy(self.intent)
    def test_clean(self):
        self.assertEqual(audit(self.intent, self.actual), [])
    def test_leak(self):
        self.actual["blue"]["prefixes"].append("198.51.100.0/24")
        self.assertEqual(audit(self.intent, self.actual), [["blue", "prefixes", "unexpected", "198.51.100.0/24"]])
    def test_import(self):
        self.actual["blue"]["imports"].append("65000:2")
        self.assertEqual(audit(self.intent, self.actual), [["blue", "imports", "unexpected", "65000:2"]])
    def test_missing(self):
        self.actual["blue"]["prefixes"] = []
        self.assertEqual(audit(self.intent, self.actual), [["blue", "prefixes", "missing", "192.0.2.0/24"]])
    def test_inventory(self):
        with self.assertRaises(ValueError):
            audit(self.intent, {})
    def test_invalid_prefix(self):
        self.actual["blue"]["prefixes"] = ["192.0.2.1/24"]
        with self.assertRaises(ValueError):
            audit(self.intent, self.actual)

if __name__ == "__main__":
    unittest.main()
