"""AI-assisted synthetic regression cases."""
import unittest
from address_groups import expand

class AddressGroups(unittest.TestCase):
    def test_nested(self):
        self.assertEqual(expand({"a":["192.0.2.0/25"],"b":["192.0.2.128/25","@a"]})["b"], ["192.0.2.0/24"])
    def test_cycle(self):
        with self.assertRaises(ValueError):
            expand({"a":["@b"],"b":["@a"]})
    def test_unknown(self):
        with self.assertRaises(ValueError):
            expand({"a":["@missing"]})
    def test_unused_invalid(self):
        with self.assertRaises(ValueError):
            expand({"a":["192.0.2.0/24"],"unused":["bad"]})
    def test_empty(self):
        with self.assertRaises(ValueError):
            expand({"a":[]})
    def test_ipv6(self):
        with self.assertRaises(ValueError):
            expand({"a":["2001:db8::/32"]})

if __name__ == "__main__":
    unittest.main()
