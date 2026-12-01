"""AI-assisted synthetic regression tests."""
import unittest
from objects import resolve, audit_objects

class ObjectsTest(unittest.TestCase):
    def test_nested(self):
        self.assertEqual([str(x) for x in resolve(["g"], {"a":"192.0.2.0/25","b":"192.0.2.128/25"}, {"g":["a","h"],"h":["b"]})], ["192.0.2.0/24"])
    def test_cycle(self):
        with self.assertRaises(ValueError):
            resolve(["g"], {}, {"g":["h"],"h":["g"]})
    def test_missing(self):
        with self.assertRaises(ValueError):
            resolve(["missing"], {}, {})
    def test_ambiguous(self):
        with self.assertRaises(ValueError):
            resolve(["a"], {"a":"192.0.2.0/24"}, {"a":["a"]})
    def test_ipv6(self):
        with self.assertRaises(ValueError):
            resolve(["a"], {"a":"2001:db8::/32"}, {})
    def test_collective(self):
        import json
        from pathlib import Path
        data = json.loads(Path(__file__).with_name("objects-example.json").read_text())
        self.assertEqual(audit_objects(data), [{"rule":30,"kind":"shadowed-action","contributors":[10,20]}])
    def test_disabled(self):
        import json
        from pathlib import Path
        data = json.loads(Path(__file__).with_name("objects-example.json").read_text())
        data["rules"][0]["enabled"] = False
        self.assertEqual(audit_objects(data)[0]["kind"], "partial")

if __name__ == "__main__":
    unittest.main()
