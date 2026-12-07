import unittest
from route_guard import assess

class GuardTests(unittest.TestCase):
    def setUp(self):
        self.p = "192.0.2.0/24"
        self.intent = {"exports": {"edge-a": [self.p], "edge-b": [self.p]},
                       "required_paths": {self.p: ["edge-a", "edge-b"]}}
        self.observed = {"exports": {"edge-a": [self.p], "edge-b": []},
                         "paths": {self.p: ["edge-a"]}}
    def test_normal(self):
        self.assertEqual(assess(self.intent, self.observed), [])
    def test_failover(self):
        self.observed["paths"][self.p] = ["edge-b"]
        self.assertEqual(assess(self.intent, self.observed), [])
    def test_more_specific_leak(self):
        self.observed["exports"]["edge-a"].append("192.0.2.0/25")
        self.assertIn(["unexpected_export", "edge-a", "192.0.2.0/25"], assess(self.intent, self.observed))
    def test_missing_snapshot(self):
        del self.observed["exports"]["edge-b"]
        self.assertIn(["missing_export_snapshot", "edge-b"], assess(self.intent, self.observed))
    def test_loss(self):
        self.observed["paths"][self.p] = []
        self.assertIn(["no_approved_path", self.p], assess(self.intent, self.observed))
    def test_unknown_path(self):
        self.observed["paths"][self.p].append("edge-c")
        self.assertIn(["unapproved_path", self.p], assess(self.intent, self.observed))
    def test_invalid_prefix(self):
        self.observed["exports"]["edge-a"] = ["192.0.2.1/24"]
        with self.assertRaises(ValueError):
            assess(self.intent, self.observed)

    def test_string_export_rejected(self):
        self.observed["exports"]["edge-a"] = self.p
        with self.assertRaises(ValueError):
            assess(self.intent, self.observed)

    def test_invalid_unmonitored_path_rejected(self):
        self.observed["paths"]["198.51.100.0/24"] = "edge-a"
        with self.assertRaises(ValueError):
            assess(self.intent, self.observed)

    def test_undeclared_intent_peer_rejected(self):
        self.intent["required_paths"][self.p] = ["edge-c"]
        with self.assertRaises(ValueError):
            assess(self.intent, self.observed)

    def test_empty_required_peers_rejected(self):
        self.intent["required_paths"][self.p] = []
        with self.assertRaises(ValueError):
            assess(self.intent, self.observed)

    def test_observed_netmask_alias(self):
        self.observed["paths"] = {"192.0.2.0/255.255.255.0": ["edge-a"]}
        self.assertEqual(assess(self.intent, self.observed), [])

    def test_intent_netmask_alias(self):
        self.intent["required_paths"] = {"192.0.2.0/255.255.255.0": ["edge-a"]}
        self.assertEqual(assess(self.intent, self.observed), [])

    def test_duplicate_observed_alias_rejected(self):
        self.observed["paths"]["192.0.2.0/255.255.255.0"] = ["edge-b"]
        with self.assertRaisesRegex(ValueError, "duplicate canonical"):
            assess(self.intent, self.observed)

    def test_duplicate_intent_alias_rejected(self):
        self.intent["required_paths"]["192.0.2.0/255.255.255.0"] = ["edge-b"]
        with self.assertRaisesRegex(ValueError, "duplicate canonical"):
            assess(self.intent, self.observed)

    def test_fresh_snapshot(self):
        self.intent["max_age_seconds"] = 60
        self.observed.update(collected_at="2026-01-01T00:00:00Z", evaluated_at="2026-01-01T00:01:00Z")
        self.assertEqual(assess(self.intent, self.observed), [])

    def test_stale_snapshot(self):
        self.intent["max_age_seconds"] = 60
        self.observed.update(collected_at="2026-01-01T00:00:00Z", evaluated_at="2026-01-01T00:01:01Z")
        self.assertIn(["stale_snapshot"], assess(self.intent, self.observed))

    def test_future_snapshot(self):
        self.intent["max_age_seconds"] = 60
        self.observed.update(collected_at="2026-01-01T00:01:00Z", evaluated_at="2026-01-01T00:00:00Z")
        self.assertIn(["future_snapshot"], assess(self.intent, self.observed))

    def test_naive_timestamp(self):
        self.intent["max_age_seconds"] = 60
        self.observed.update(collected_at="2026-01-01T00:00:00", evaluated_at="2026-01-01T00:01:00Z")
        with self.assertRaises(ValueError):
            assess(self.intent, self.observed)

if __name__ == "__main__":
    unittest.main()
