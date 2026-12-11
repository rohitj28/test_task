"""AI-assisted synthetic regression cases."""
import unittest
from alert_topology import expand_topology, correlate_transitive

class TopologyTests(unittest.TestCase):
    def test_chain(self):
        self.assertEqual(expand_topology({'app':['router'],'router':['wan']})['app'], ['router','wan'])
    def test_diamond(self):
        self.assertEqual(expand_topology({'app':['a','b'],'a':['wan'],'b':['wan']})['app'], ['a','b','wan'])
    def test_cycle(self):
        with self.assertRaises(ValueError):
            expand_topology({'a':['b'],'b':['a']})
    def test_self_cycle(self):
        with self.assertRaises(ValueError):
            expand_topology({'a':['a']})
    def test_empty(self):
        self.assertEqual(expand_topology({}), {})
    def test_invalid(self):
        with self.assertRaises(ValueError):
            expand_topology({'a':'wan'})
    def test_missing_intermediate_alert(self):
        events = [dict(id='1',node='wan',time='2026-01-01T00:00:00Z'),dict(id='2',node='app',time='2026-01-01T00:01:00Z')]
        self.assertEqual(correlate_transitive(events,{'app':['router'],'router':['wan']})['2'], ['1'])

    def test_invalid_container(self):
        for value in (None, [], 'wan', 42):
            with self.subTest(value=value), self.assertRaises(ValueError):
                expand_topology(value)

    def test_duplicate_parent(self):
        self.assertEqual(expand_topology({'app':['wan','wan']})['app'], ['wan'])

    def test_blank_identifiers(self):
        for graph in ({'  ': []}, {'app': ['\t']}, {'\n': ['wan']}):
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                expand_topology(graph)

    def test_resource_limits(self):
        graph = {'app': ['router'], 'router': ['wan']}
        for limits in (dict(max_nodes=2), dict(max_edges=1), dict(max_pairs=2)):
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                expand_topology(graph, **limits)
        self.assertEqual(expand_topology(graph, max_nodes=3, max_edges=2, max_pairs=3)['app'], ['router', 'wan'])

    def test_duplicate_edges_count_towards_input_limit(self):
        with self.assertRaises(ValueError):
            expand_topology({'app': ['wan', 'wan']}, max_edges=1)

    def test_invalid_limits(self):
        for value in (-1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                expand_topology({}, max_nodes=value)
