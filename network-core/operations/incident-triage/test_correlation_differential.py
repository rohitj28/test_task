"""AI-assisted synthetic reference: deterministic differential regression."""
import random
import unittest
from datetime import datetime, timedelta, timezone
from alert_correlation import correlate


def reference(events, dependencies, window):
    return reference_sample(events, dependencies, window, events)


def reference_sample(events, dependencies, window, targets):
    stamps = {e["id"]: datetime.fromisoformat(e["time"]) for e in events}
    return {
        e["id"]: sorted(
            u["id"] for u in events
            if u["node"] != e["node"]
            and u["node"] in dependencies.get(e["node"], [])
            and 0 <= (stamps[e["id"]] - stamps[u["id"]]).total_seconds() <= window
        ) for e in targets
    }


class DifferentialTests(unittest.TestCase):
    def test_seeded_alert_storms(self):
        rng = random.Random(42)
        epoch = datetime(2026, 1, 1, tzinfo=timezone.utc)
        nodes = ["wan", "app", "edge", "dns"]
        for trial in range(40):
            events = [
                {"id": str(i), "node": rng.choice(nodes),
                 "time": (epoch + timedelta(seconds=rng.randrange(120))).astimezone(
                     timezone(timedelta(hours=rng.choice([-5, 0, 3])))).isoformat()}
                for i in range(80)
            ]
            deps = {n: rng.choices(nodes, k=4) for n in nodes}
            window = rng.choice([0, 1, 30, 120])
            rng.shuffle(events)
            with self.subTest(trial=trial):
                self.assertEqual(correlate(events, deps, window),
                                 reference(events, deps, window))

    def test_empty_snapshot(self):
        self.assertEqual(correlate([], {"app": ["wan"]}), {})
