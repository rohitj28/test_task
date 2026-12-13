"""AI-assisted synthetic regression cases."""
import unittest
from assurance import assured_brief

class AssuranceTests(unittest.TestCase):
    def setUp(self):
        self.d = dict(as_of="2026-01-01T12:30:00Z", opened="2026-01-01T12:00:00Z",
                      next_update="2026-01-01T12:35:00Z", priority="P1",
                      service="Synthetic API", impact="Recovered", owner="Commander",
                      next_action="Review evidence")
        keys = ("telemetry", "service_probe", "owner_approval")
        self.d["verification"] = dict.fromkeys(keys, True)
        self.d["evidence_records"] = {k: dict(reference="synthetic-"+k, observed_at=self.d["opened"]) for k in keys}
    def test_boundary(self):
        r = assured_brief(self.d)
        self.assertEqual(r["evidence_gaps"], {})
        self.assertFalse(r["closure_authorized"])
    def test_stale(self):
        self.assertEqual(assured_brief(self.d, 29)["evidence_gaps"]["telemetry"], "stale")
    def test_missing(self):
        del self.d["evidence_records"]["service_probe"]
        self.assertEqual(assured_brief(self.d)["status"], "investigating")
    def test_future(self):
        self.d["evidence_records"]["telemetry"]["observed_at"] = "2026-01-01T12:31:00Z"
        self.assertEqual(assured_brief(self.d)["evidence_gaps"]["telemetry"], "invalid chronology")
    def test_supplier(self):
        self.d["supplier"] = dict(reference="SYN-1", owner="Supplier", response_due=self.d["as_of"], acknowledged=True)
        self.assertEqual(assured_brief(self.d)["evidence_gaps"]["supplier"], "missing")
    def test_failed_probe(self):
        self.d["verification"]["service_probe"] = False
        self.assertEqual(assured_brief(self.d)["evidence_gaps"]["service_probe"], "failed verification")
    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            assured_brief(self.d, True)

    def supplier_record(self, restored):
        self.d["supplier"] = dict(reference="SYN-1", owner="Supplier", response_due=self.d["as_of"], acknowledged=True)
        self.d["evidence_records"]["supplier"] = dict(reference="synthetic-supplier", observed_at=self.d["as_of"], restored=restored)

    def test_acknowledgement_is_not_restoration(self):
        self.supplier_record(False)
        result = assured_brief(self.d)
        self.assertEqual(result["evidence_gaps"]["supplier"], "supplier restoration unconfirmed")
        self.assertEqual(result["status"], "investigating")

    def test_explicit_restoration(self):
        self.supplier_record(True)
        self.assertEqual(assured_brief(self.d)["evidence_gaps"], {})

    def test_combined_failures(self):
        self.supplier_record(False)
        self.d["verification"]["service_probe"] = False
        self.d["evidence_records"]["service_probe"]["observed_at"] = self.d["as_of"]
        self.d["evidence_records"]["owner_approval"]["observed_at"] = self.d["as_of"]
        result = assured_brief(self.d, 15)
        self.assertEqual(result["evidence_gaps"], {"telemetry": "stale", "service_probe": "failed verification", "supplier": "supplier restoration unconfirmed"})
        self.assertFalse(result["closure_authorized"])
