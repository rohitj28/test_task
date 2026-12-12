"""AI-assisted synthetic regression tests."""
import unittest
from supplier_review import review

class SupplierTests(unittest.TestCase):
    def setUp(self):
        self.data = {"as_of":"2026-01-01T12:00:00Z","tickets":[
            {"id":"S1","opened_at":"2026-01-01T11:00:00Z",
             "next_update_due":"2026-01-01T12:00:00Z","owner":"duty"}]}
    def test_boundary(self):
        self.assertTrue(review(self.data)[0]["update_due"])
    def test_future(self):
        self.data["tickets"][0]["next_update_due"]="2026-01-01T12:01:00Z"
        self.assertEqual(review(self.data)[0]["action"],"track")
    def test_owner(self):
        self.data["tickets"][0]["owner"]=" "
        self.assertTrue(review(self.data)[0]["owner_missing"])
    def test_duplicate(self):
        self.data["tickets"] *= 2
        with self.assertRaises(ValueError): review(self.data)
    def test_naive(self):
        self.data["as_of"]="2026-01-01T12:00:00"
        with self.assertRaises(ValueError): review(self.data)
    def test_no_closure(self):
        self.assertFalse(review(self.data)[0]["closure_authorized"])
    def test_chronology(self):
        self.data["tickets"][0]["opened_at"]="2026-01-01T13:00:00Z"
        with self.assertRaises(ValueError): review(self.data)
