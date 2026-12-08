"""AI-assisted offline reference; Python 3.10+, synthetic inputs only."""
import json
import sys
from datetime import datetime

def stamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    t = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

def assess(data):
    start, end = stamp(data["window_start"]), stamp(data["window_end"])
    if end <= start:
        raise ValueError("invalid window")
    target = data["target_percent"]
    if type(target) not in (int, float) or not 0 <= target <= 100:
        raise ValueError("invalid target")
    intervals = []
    for event in data["outages"]:
        a, b = stamp(event["start"]), stamp(event["end"])
        if b <= a:
            raise ValueError("invalid outage")
        if max(a, start) < min(b, end):
            intervals.append((max(a, start), min(b, end)))
    merged = []
    for a, b in sorted(intervals):
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    downtime = sum((b-a).total_seconds() for a,b in merged)
    total = (end-start).total_seconds()
    availability = 100*(1-downtime/total)
    complete = data.get("evidence_complete") is True
    return {"downtime_seconds": downtime, "availability_percent": availability,
            "status": ("met" if availability >= target else "breached") if complete else "unknown"}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(assess(json.load(f)), indent=2))
