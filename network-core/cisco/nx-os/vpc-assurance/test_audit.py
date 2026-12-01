import copy
import json
import unittest
from pathlib import Path
from audit import assess

class TestVPC(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("example.json").read_text())
    def test_healthy(self):
        self.assertTrue(assess(self.data)["candidate"])
    def test_peer_link(self):
        self.data["peers"][0]["peer_link_up"] = False
        self.assertFalse(assess(self.data)["candidate"])
    def test_keepalive(self):
        self.data["peers"][1]["keepalive_up"] = False
        self.assertFalse(assess(self.data)["candidate"])
    def test_vlan_mismatch(self):
        self.data["peers"][1]["vlans"] = [100]
        self.assertFalse(assess(self.data)["candidate"])
    def test_role(self):
        self.data["peers"][1]["role"] = "primary"
        self.assertFalse(assess(self.data)["candidate"])
    def test_duplicate_peer(self):
        self.data["peers"][1] = copy.deepcopy(self.data["peers"][0])
        with self.assertRaises(ValueError):
            assess(self.data)
    def test_consistency(self):
        self.data["peers"][0]["consistency_ok"] = False
        self.assertFalse(assess(self.data)["candidate"])

if __name__ == "__main__":
    unittest.main()
