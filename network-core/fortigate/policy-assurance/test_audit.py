import unittest
from audit import audit

def rule(id, src="10.0.0.0/8", dst="192.0.2.0/24", action="accept", **kw):
    return dict(id=id, src=src, dst=dst, action=action,
                **({"ingress":"users","egress":"apps","service":"tcp/443","enabled":True} | kw))

class PolicyTests(unittest.TestCase):
    def test_shadow(self):
        self.assertEqual(audit([rule(1),rule(2,src="10.1.0.0/16",action="deny")])[0]["kind"],"shadowed")
    def test_redundancy(self):
        self.assertEqual(audit([rule(1),rule(2)])[0]["kind"],"redundant")
    def test_overlap(self):
        self.assertEqual(audit([rule(1,src="10.1.0.0/16"),rule(2)])[0]["kind"],"overlap-review")
    def test_disabled(self):
        self.assertEqual(audit([rule(1,enabled=False),rule(2)]),[])
    def test_zone(self):
        self.assertEqual(audit([rule(1),rule(2,ingress="guest")]),[])
    def test_service(self):
        self.assertEqual(audit([rule(1),rule(2,service="tcp/22")]),[])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            audit([rule(1),rule(1)])
if __name__ == "__main__":
    unittest.main()
