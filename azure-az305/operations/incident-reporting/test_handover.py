"""AI-assisted synthetic regression cases."""
import json
import unittest
from pathlib import Path
from handover import handover

class HandoverTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("handover-example.json").read_text())
    def test_candidate_never_authorizes_closure(self):
        result = handover(self.data)
        self.assertEqual(result["brief"]["status"], "restoration candidate")
        self.assertFalse(result["closure_authorized"])
    def test_supplier_gap_assigned(self):
        self.data["evidence_records"]["supplier"]["restored"] = False
        result = handover(self.data)
        self.assertEqual(result["brief"]["status"], "investigating")
        self.assertIn({"owner": "Synthetic carrier", "action": "Resolve supplier: supplier restoration unconfirmed"}, result["actions"])
    def test_overdue_supplier(self):
        self.data["supplier"]["acknowledged"] = False
        self.assertIn({"owner": "Synthetic carrier", "action": "Escalate supplier acknowledgement"}, handover(self.data)["actions"])
    def test_missing_probe(self):
        del self.data["evidence_records"]["service_probe"]
        self.assertEqual(handover(self.data)["brief"]["evidence_gaps"]["service_probe"], "missing")
    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            handover(self.data, 0)
