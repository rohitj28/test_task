"""Synthetic regression cases."""
import unittest
from alert_correlation import correlate

def event(key, node, time):
    return dict(id=key, node=node, time="2026-01-01T00:"+time+"Z")

class CorrelationTests(unittest.TestCase):
    def test_upstream(self):
        self.assertEqual(correlate([event("a","wan","00:00"),event("b","app","05:00")],{"app":["wan"]})["b"],["a"])
    def test_outside_window(self):
        self.assertEqual(correlate([event("a","wan","00:00"),event("b","app","05:01")],{"app":["wan"]})["b"],[])
    def test_future(self):
        self.assertEqual(correlate([event("a","wan","01:00"),event("b","app","00:00")],{"app":["wan"]})["b"],[])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            correlate([event("a","wan","00:00")]*2,{})
    def test_unrelated(self):
        self.assertEqual(correlate([event("a","wan","00:00"),event("b","app","00:01")],{})["b"],[])
