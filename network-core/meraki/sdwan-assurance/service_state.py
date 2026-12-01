"""AI-assisted synthetic reference, Python 3.10+, offline only."""
import argparse
import json
from assure import assess

def classify(snapshot):
    full = assess(snapshot)
    s = snapshot if isinstance(snapshot, dict) else {}
    links = s.get("links")
    links = links if isinstance(links, dict) else {}
    active = s.get("active")
    link = links.get(active) if isinstance(active, str) else None
    def fresh(e):
        return isinstance(e, dict) and type(e.get("age_seconds")) in (int, float) and 0 <= e["age_seconds"] <= 120
    probes = s.get("probes")
    probes = probes if isinstance(probes, dict) else {}
    available = active in ("wan1", "wan2") and fresh(link) and link.get("state") == "up" and all(
        fresh(probes.get(p)) and probes[p].get("passed") is True for p in ("dns", "application", "vpn"))
    return {"service_verified": available, "resilience_verified": full["restored"],
            "state": "healthy" if full["restored"] else "degraded" if available else "unverified",
            "blockers": full["blockers"], "closure_requires_human_review": True}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot")
    args = p.parse_args()
    try:
        with open(args.snapshot, encoding="utf-8") as f:
            result = classify(json.load(f))
    except (OSError, ValueError):
        result = classify(None)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["resilience_verified"] else 1)
