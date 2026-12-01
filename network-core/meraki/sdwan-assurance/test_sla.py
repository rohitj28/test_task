import unittest
from sla import assess

class ClockTests(unittest.TestCase):
    def setUp(self):
        self.d = dict(start='2026-12-01T09:00:00Z', verified='2026-12-01T10:00:00Z', target_minutes=60)
    def test_boundary(self):
        self.assertTrue(assess(self.d)['target_met'])
    def test_breach(self):
        self.d['target_minutes'] = 59
        self.assertFalse(assess(self.d)['target_met'])
    def test_overlap(self):
        self.d['approved_pauses'] = [dict(start='2026-12-01T09:10:00Z', end='2026-12-01T09:30:00Z'), dict(start='2026-12-01T09:20:00Z', end='2026-12-01T09:40:00Z')]
        self.assertEqual(assess(self.d)['paused_seconds'], 1800)
    def test_outside(self):
        self.d['approved_pauses'] = [dict(start='2026-12-01T08:10:00Z', end='2026-12-01T09:30:00Z')]
        with self.assertRaises(ValueError): assess(self.d)
    def test_naive(self):
        self.d['start'] = '2026-12-01T09:00:00'
        with self.assertRaises(ValueError): assess(self.d)
    def test_reverse(self):
        self.d['verified'] = '2026-12-01T08:00:00Z'
        with self.assertRaises(ValueError): assess(self.d)
