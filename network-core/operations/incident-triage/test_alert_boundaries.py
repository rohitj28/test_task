"""AI-assisted synthetic boundary regression tests."""
import unittest
from alert_correlation import correlate

class BoundaryTests(unittest.TestCase):
    def test_offset_equivalence(self):
        events = [dict(id='a', node='wan', time='2026-01-01T01:00:00+01:00'), dict(id='b', node='app', time='2026-01-01T00:00:00Z')]
        self.assertEqual(correlate(events, {'app':['wan']}, 0)['b'], ['a'])
    def test_naive_rejected(self):
        with self.assertRaises(ValueError):
            correlate([dict(id='a', node='wan', time='2026-01-01T00:00:00')], {})
    def test_invalid_windows(self):
        for window in (-1, True, 1.5):
            with self.subTest(window=window), self.assertRaises(ValueError):
                correlate([], {}, window)
    def test_same_node_excluded(self):
        events = [dict(id=k, node='wan', time='2026-01-01T00:00:00Z') for k in ('a','b')]
        self.assertEqual(correlate(events, {'wan':['wan']}), {'a':[], 'b':[]})
    def test_empty(self):
        self.assertEqual(correlate([], {}), {})
