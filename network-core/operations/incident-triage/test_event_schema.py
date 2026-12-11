"""AI-assisted synthetic reference regression tests, Python 3.10+."""
import unittest
from alert_correlation import correlate

class EventSchemaTests(unittest.TestCase):
    def test_invalid_container(self):
        for value in (None, {}, "events", 1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                correlate(value, {})

    def test_invalid_record(self):
        for value in (None, [], {}, {"id": "a", "node": "r", "time": 1},
                      {"id": " ", "node": "r", "time": "2026-01-01T00:00:00Z"}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                correlate([value], {})

    def test_valid_record(self):
        self.assertEqual(correlate([{"id": "a", "node": "r",
            "time": "2026-01-01T00:00:00Z"}], {}), {"a": []})

if __name__ == "__main__":
    unittest.main()
