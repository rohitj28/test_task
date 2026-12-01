import unittest
from diagnose import diagnose

class TestDiagnostics(unittest.TestCase):
    def setUp(self):
        self.flow = dict(src="192.0.2.1", dst="198.51.100.2", port=443, protocol="TCP")
        self.event = dict(self.flow, time="2026-12-01T03:59:00Z", action="Deny")
        self.data = dict(as_of="2026-12-01T04:00:00Z", flow=self.flow, events=[self.event])
    def test_deny(self):
        self.assertEqual(diagnose(self.data), "observed_deny")
    def test_allow(self):
        self.event["action"] = "Allow"
        self.assertEqual(diagnose(self.data), "observed_allow_not_recovery")
    def test_stale(self):
        self.event["time"] = "2026-12-01T03:54:00Z"
        self.assertEqual(diagnose(self.data), "insufficient_evidence")
    def test_conflict(self):
        self.data["events"].append(dict(self.event, action="Allow"))
        self.assertEqual(diagnose(self.data), "conflicting_evidence")
    def test_other_flow(self):
        self.event["port"] = 80
        self.assertEqual(diagnose(self.data), "insufficient_evidence")
    def test_future(self):
        self.event["time"] = "2026-12-01T04:01:00Z"
        with self.assertRaises(ValueError):
            diagnose(self.data)
    def test_missing(self):
        self.data["events"] = []
        self.assertEqual(diagnose(self.data), "insufficient_evidence")

if __name__ == "__main__":
    unittest.main()
