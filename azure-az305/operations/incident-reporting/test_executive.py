"""AI-assisted synthetic regression cases."""
import unittest
from executive import executive

def fixture():
    return dict(priority="P1", service="Synthetic hub", impact="Probe failure",
        owner="Duty lead", next_action="Inspect routes",
        opened="2026-01-01T10:00:00Z", as_of="2026-01-01T10:15:00Z",
        next_update="2026-01-01T10:10:00Z",
        verification=dict(telemetry=False, service_probe=True, owner_approval=True))

class ExecutiveTests(unittest.TestCase):
    def test_escalation_boundary(self):
        self.assertIn("Escalate overdue communications", executive(fixture())["decisions_required"])

    def test_due_not_escalated(self):
        d = fixture()
        d["as_of"] = d["next_update"]
        self.assertIn("Issue stakeholder update", executive(d)["decisions_required"])

    def test_no_automatic_closure(self):
        d = fixture()
        d["verification"]["telemetry"] = True
        r = executive(d)
        self.assertFalse(r["closure_authorized"])
        self.assertIn("Seek incident commander closure decision", r["decisions_required"])

    def test_supplier_escalation(self):
        d = fixture()
        d["supplier"] = dict(reference="SYN-1", owner="Duty lead",
            response_due=d["as_of"], acknowledged=False)
        self.assertIn("Escalate supplier acknowledgement", executive(d)["decisions_required"])

    def test_invalid_priority(self):
        d = fixture()
        d["priority"] = "P3"
        with self.assertRaises(ValueError):
            executive(d)
