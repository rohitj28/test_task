import unittest
from prefix_policy import unexpected

class PrefixPolicyTests(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(unexpected(["198.51.100.0/24"], ["198.51.100.0/24"]), [])
    def test_more_specific(self):
        self.assertEqual(unexpected(["198.51.100.0/25"], ["198.51.100.0/24"]), ["198.51.100.0/25"])
    def test_default(self):
        self.assertEqual(unexpected(["0.0.0.0/0"], []), ["0.0.0.0/0"])
    def test_ipv6(self):
        self.assertEqual(unexpected(["2001:db8::/32"], ["2001:db8::/32"]), [])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            unexpected(["192.0.2.1/24"], [])

if __name__ == "__main__":
    unittest.main()
