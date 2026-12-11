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

    def test_indexed_window_and_order(self):
        def event(i, node, time):
            return {"id": i, "node": node, "time": time}
        events = [
            event("z", "wan", "2026-01-01T00:00:00Z"),
            event("a", "wan", "2026-01-01T01:05:00+01:00"),
            event("old", "wan", "2025-12-31T23:59:59Z"),
            event("future", "wan", "2026-01-01T00:05:01Z"),
            event("self", "app", "2026-01-01T00:05:00Z"),
            event("target", "app", "2026-01-01T00:05:00Z"),
            event("unrelated", "other", "2026-01-01T00:05:00Z"),
        ]
        deps = {"app": ["wan", "wan", "app", "missing"]}
        self.assertEqual(correlate(events, deps)["target"], ["a", "z"])
        self.assertEqual(correlate(events, deps, 0)["target"], ["a"])
        self.assertEqual(correlate(list(reversed(events)), deps),
                         correlate(events, deps))

if __name__ == "__main__":
    unittest.main()
