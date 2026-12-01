"""AI-assisted offline WAN assurance; synthetic inputs only."""
import json
import sys
from datetime import datetime

def assess(expected, observations, now, max_age=300):
    if not expected or len(set(expected)) != len(expected) or max_age <= 0:
        raise ValueError("invalid inventory or freshness threshold")
    if now.utcoffset() is None:
        raise ValueError("timezone required")
    seen = {}
    for row in observations:
        key = row["link"]
        if key in seen or key not in expected:
            raise ValueError("duplicate or unexpected link")
        stamp = datetime.fromisoformat(row["timestamp"])
        age = (now - stamp).total_seconds()
        if age < 0 or row["state"] not in ("up", "down", "degraded"):
            raise ValueError("invalid telemetry")
        seen[key] = "stale" if age > max_age else row["state"]
    findings = {key: seen.get(key, "missing") for key in expected}
    return {"links": findings, "restoration_candidate": all(v == "up" for v in findings.values())}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    result = assess(data["expected"], data["observations"], datetime.fromisoformat(data["now"]))
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["restoration_candidate"] else 1)
