"""AI-assisted synthetic reference, Python 3.10+. No live inputs.

Run python benchmark_correlation.py --events 1000 from this directory.
Measures local elapsed time, not production capacity. Candidate counts
are checked against an independent reference for sampled downstream alerts
against the full upstream population. Targets span the input order.
"""
import argparse
import random
from datetime import datetime, timedelta, timezone
from time import perf_counter
from alert_correlation import correlate
from test_correlation_differential import reference_sample as reference


def snapshot(count, seed=42):
    if type(count) is not int or not 0 <= count <= 10000:
        raise ValueError("count must be an integer in 0..10000")
    rng = random.Random(seed)
    epoch = datetime(2026, 1, 1, tzinfo=timezone.utc)
    nodes = ["wan", "edge", "app", "dns"]
    return [
        {"id": str(i), "node": rng.choice(nodes),
         "time": (epoch + timedelta(seconds=rng.randrange(86400))).isoformat()}
        for i in range(count)
    ]


def measure(count):
    events = snapshot(count)
    deps = {"app": ["wan", "edge"], "dns": ["wan"]}
    sample = events if count <= 200 else [events[i * (count - 1) // 199] for i in range(200)]
    start = perf_counter()
    result = correlate(events, deps, 300)
    elapsed = perf_counter() - start
    if {e['id']: result[e['id']] for e in sample} != reference(events, deps, 300, sample):
        raise RuntimeError("reference mismatch; quarantine results")
    return {"events": count, "candidate_pairs": sum(map(len, result.values())),
            "elapsed_seconds": elapsed, "reference_sample": len(sample)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=int, default=1000)
    args = parser.parse_args()
    print(measure(args.events))
