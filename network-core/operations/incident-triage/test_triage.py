import unittest
from triage import triage

def sample(*states, critical=False):
    return {"critical_service_down": critical,
            "sites": [{"id": str(i), "state": s} for i,s in enumerate(states)]}

class TriageTests(unittest.TestCase):
    def test_widespread(self):
        self.assertEqual(triage(sample("down","down","down"))["priority"], "P1-candidate")
    def test_critical(self):
        self.assertEqual(triage(sample("healthy", critical=True))["priority"], "P1-candidate")
    def test_single_site(self):
        self.assertEqual(triage(sample("down"))["priority"], "P2-candidate")
    def test_degraded(self):
        self.assertFalse(triage(sample("degraded"))["restoration_candidate"])
    def test_unknown(self):
        self.assertFalse(triage(sample("unknown"))["restoration_candidate"])
    def test_healthy(self):
        self.assertTrue(triage(sample("healthy"))["restoration_candidate"])
    def test_duplicate(self):
        d = sample("healthy","down")
        d["sites"][1]["id"] = "0"
        with self.assertRaises(ValueError): triage(d)
    def test_invalid(self):
        with self.assertRaises(ValueError): triage(sample("missing"))
