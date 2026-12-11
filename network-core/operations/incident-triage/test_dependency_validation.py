"""AI-assisted synthetic reference regression tests; Python 3.10+."""
import unittest
from alert_correlation import correlate


class DependencyValidationTests(unittest.TestCase):
    def test_invalid_dependencies(self):
        for value in (None, [], {"": []}, {"app": "wan"},
                      {"app": [None]}, {"app": [" "]}, {1: []}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                correlate([], value)

    def test_invalid_windows(self):
        for value in (-1, True, 1.5, 10**30):
            with self.subTest(value=value), self.assertRaises(ValueError):
                correlate([], {}, value)

    def test_tuple_and_underflow(self):
        events = [
            {"id": "u", "node": "wan", "time": "0001-01-01T00:00:00+00:00"},
            {"id": "d", "node": "app", "time": "0001-01-01T00:00:01+00:00"},
        ]
        self.assertEqual(correlate(events, {"app": ("wan",)}, 300),
                         {"u": [], "d": ["u"]})


if __name__ == "__main__":
    unittest.main()
