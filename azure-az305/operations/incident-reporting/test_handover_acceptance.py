import unittest
from handover_acceptance import assess
class AcceptanceTests(unittest.TestCase):
    def test_boundaries(self):
        base = dict(outgoing="a", incoming="b", incident="SYN-42", acknowledged_incident="SYN-42", brief_received=True, actions_accepted=True, next_update_accepted=True)
        self.assertTrue(assess(base)["eligible_for_transfer_review"])
        for patch in (dict(incoming=" A "), dict(acknowledged_incident="other"), dict(actions_accepted=1), dict(next_update_accepted=False)):
            with self.subTest(patch=patch):
                self.assertFalse(assess(dict(base, **patch))["eligible_for_transfer_review"])
        self.assertFalse(assess(base)["closure_authorized"])
    def test_missing_identity(self):
        with self.assertRaises(ValueError):
            assess({})
