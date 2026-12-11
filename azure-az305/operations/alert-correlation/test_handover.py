"""AI-assisted synthetic regression cases."""
import unittest
from handover import handover

class HandoverTests(unittest.TestCase):
    def setUp(self):
        self.data = {"as_of": "2026-01-01T12:00:00Z", "owners": {},
                     "alerts": [{"id": "a", "service": "dns",
                                 "signal": "availability",
                                 "observed_at": "2026-01-01T11:55:00Z"}]}

    def test_missing_owner(self):
        self.assertEqual(handover(self.data)[0]["action"], "assign_incident_owner")

    def test_owned_availability(self):
        self.data["owners"]["dns"] = "synthetic-team"
        result = handover(self.data)[0]
        self.assertEqual(result["action"], "review_availability")
        self.assertFalse(result["closure_authorized"])

    def test_owned_dependency(self):
        self.data["owners"]["dns"] = "synthetic-team"
        self.data["alerts"][0]["signal"] = "dependency"
        self.assertEqual(handover(self.data)[0]["action"], "review_telemetry")

    def test_invalid_owner(self):
        self.data["owners"]["dns"] = " "
        with self.assertRaises(ValueError):
            handover(self.data)

    def test_stale_alert_not_closure(self):
        self.data["alerts"][0]["observed_at"] = "2026-01-01T11:00:00Z"
        self.assertEqual(handover(self.data), [])

    def test_missing_inventory(self):
        del self.data["owners"]
        with self.assertRaises(ValueError):
            handover(self.data)

    def test_blank_service_key(self):
        self.data["owners"] = {" ": "synthetic-team"}
        with self.assertRaises(ValueError):
            handover(self.data)

    def test_non_mapping_inventory(self):
        self.data["owners"] = []
        with self.assertRaises(ValueError):
            handover(self.data)
