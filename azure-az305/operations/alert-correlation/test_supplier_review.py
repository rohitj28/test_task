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
    def test_unowned_before_deadline(self):
        self.data["tickets"][0]["next_update_due"]="2026-01-01T12:15:00Z"
        for owner in (None, "", " "):
            with self.subTest(owner=owner):
                self.data["tickets"][0]["owner"]=owner
                result=review(self.data)[0]
                self.assertFalse(result["update_due"])
                self.assertEqual(result["action"], "escalate")
                self.assertFalse(result["closure_authorized"])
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

    def test_non_string_timestamp(self):
        for value in (None, 123, []):
            with self.subTest(value=value):
                self.data["as_of"] = value
                with self.assertRaises(ValueError): review(self.data)

    def test_offset_equivalence(self):
        self.data["as_of"] = "2026-01-01T13:00:00+01:00"
        self.assertTrue(review(self.data)[0]["update_due"])

    def test_deadline_before_open(self):
        self.data["tickets"][0]["next_update_due"] = "2026-01-01T10:59:00Z"
        with self.assertRaises(ValueError): review(self.data)

    def test_normalized_duplicate(self):
        self.data["tickets"].append(dict(self.data["tickets"][0], id=" S1 "))
        with self.assertRaises(ValueError): review(self.data)

    def test_normalized_id(self):
        self.data["tickets"][0]["id"] = " S1 "
        self.assertEqual(review(self.data)[0]["id"], "S1")

    def test_invalid_export_shape(self):
        for value in ({}, "", None, [None]):
            with self.subTest(value=value):
                self.data["tickets"] = value
                with self.assertRaises(ValueError): review(self.data)

    def test_missing_export_fields(self):
        for value in (None, [], {}, {"as_of": self.data["as_of"]}):
            with self.subTest(value=value):
                with self.assertRaises(ValueError): review(value)

    def test_missing_ticket_fields(self):
        for field in ("id", "opened_at", "next_update_due"):
            with self.subTest(field=field):
                ticket = dict(self.data["tickets"][0])
                del ticket[field]
                with self.assertRaises(ValueError):
                    review(dict(self.data, tickets=[ticket]))

    def test_reason_codes(self):
        ticket = self.data["tickets"][0]
        for owner, due, expected in [
            ("duty", "12:00", ["UPDATE_DUE"]),
            (None, "12:01", ["OWNER_MISSING"]),
            (None, "12:00", ["OWNER_MISSING", "UPDATE_DUE"]),
            ("duty", "12:01", []),
        ]:
            with self.subTest(owner=owner, due=due):
                ticket["owner"] = owner
                ticket["next_update_due"] = f"2026-01-01T{due}:00Z"
                result = review(self.data)[0]
                self.assertEqual(result["reasons"], expected)
                self.assertEqual(result["action"], "escalate" if expected else "track")
