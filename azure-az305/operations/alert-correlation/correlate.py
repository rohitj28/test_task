"""AI-assisted offline reference; synthetic normalized Azure alerts."""
import json
import sys
from datetime import datetime, timedelta

def stamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() != timedelta(0):
        raise ValueError("UTC timestamp required")
    return t

def correlate(data):
    now = stamp(data["as_of"])
    groups, seen = {}, {}
    for a in data["alerts"]:
        t = stamp(a["observed_at"])
        if t > now:
            raise ValueError("future alert")
        key = a["id"]
        if key in seen:
            if seen[key] != a:
                raise ValueError("conflicting alert ID")
            continue
        seen[key] = a
        if now - t > timedelta(minutes=30):
            continue
        service = a["service"]
        if not service or a["signal"] not in ("availability", "latency", "dependency"):
            raise ValueError("invalid service or signal")
        groups.setdefault(service, []).append(a)
    return [{"service": s, "alert_ids": sorted(a["id"] for a in alerts),
             "signals": sorted({a["signal"] for a in alerts}),
             "review_required": any(a["signal"] == "availability" for a in alerts)}
            for s, alerts in sorted(groups.items())]

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(correlate(json.load(f)), indent=2))
