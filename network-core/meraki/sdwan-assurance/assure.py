"""AI-assisted reference; synthetic data only. Python 3.10+.
Normalized observations, not a Meraki API schema. No network access.
Run python assure.py --test or python assure.py snapshot.json.
"""
import argparse
import json
import unittest

def assess(snapshot):
    """Return restoration blockers; never treat missing telemetry as healthy."""
    blockers = []
    links = snapshot.get("links", {})
    for name in ("wan1", "wan2"):
        link = links.get(name, {})
        age = link.get("age_seconds")
        if type(age) not in (int, float) or not 0 <= age <= 120:
            blockers.append(f"{name}: missing or stale telemetry")
        elif link.get("state") != "up":
            blockers.append(f"{name}: unavailable")
    active = snapshot.get("active")
    if active not in ("wan1", "wan2") or links.get(active, {}).get("state") != "up":
        blockers.append("active uplink not verified")
    for probe in ("dns", "application", "vpn"):
        if snapshot.get("probes", {}).get(probe) is not True:
            blockers.append(f"{probe}: restoration unverified")
    return {"restored": not blockers, "blockers": blockers}

class Regression(unittest.TestCase):
    def setUp(self):
        self.s = {"links": {n: {"state": "up", "age_seconds": 10}
                            for n in ("wan1", "wan2")},
                  "active": "wan2",
                  "probes": dict.fromkeys(("dns", "application", "vpn"), True)}
    def test_healthy(self):
        self.assertTrue(assess(self.s)["restored"])
    def test_degraded_redundancy(self):
        self.s["links"]["wan1"]["state"] = "down"
        self.assertFalse(assess(self.s)["restored"])
    def test_stale(self):
        self.s["links"]["wan2"]["age_seconds"] = 121
        self.assertFalse(assess(self.s)["restored"])
    def test_missing_probe(self):
        del self.s["probes"]["vpn"]
        self.assertFalse(assess(self.s)["restored"])
    def test_invalid_active(self):
        self.s["active"] = "unknown"
        self.assertFalse(assess(self.s)["restored"])

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=["assure"], verbosity=2)
    elif args.snapshot:
        with open(args.snapshot, encoding="utf-8") as f:
            result = assess(json.load(f))
        print(json.dumps(result, indent=2))
        raise SystemExit(0 if result["restored"] else 1)
    else:
        parser.error("provide snapshot or --test")
