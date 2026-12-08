"""AI-assisted synthetic regression cases."""
import unittest
from zone_assurance import assess

class ZoneTests(unittest.TestCase):
    def setUp(self):
        self.rule = dict(from_zone="users", to_zone="apps", source="192.0.2.0/24", destination="198.51.100.10/32", application="https", action="permit")
    def test_match(self):
        self.assertFalse(any(assess([self.rule], [self.rule]).values()))
    def test_missing(self):
        self.assertEqual(len(assess([self.rule], [])["missing"]), 1)
    def test_unexpected(self):
        self.assertEqual(len(assess([], [self.rule])["unexpected"]), 1)
    def test_action(self):
        self.assertEqual(len(assess([self.rule], [dict(self.rule, action="deny")])["action_mismatch"]), 1)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            assess([self.rule, self.rule], [])
    def test_reverse_zone(self):
        result = assess([self.rule], [dict(self.rule, from_zone="apps", to_zone="users")])
        self.assertEqual((len(result["missing"]), len(result["unexpected"])), (1, 1))
if __name__ == "__main__":
    unittest.main()
