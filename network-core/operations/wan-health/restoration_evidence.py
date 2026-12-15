"""AI-assisted synthetic reference work. Python 3.11+. Offline only."""
import json
import sys
from datetime import datetime, timezone

def evaluate(data):
    """Require independent successful probes after a restoration boundary."""
    boundary = datetime.fromisoformat(data["restored_at"])
    if boundary.utcoffset() is None:
        raise ValueError("timezone required")
    assessed = datetime.fromisoformat(data["assessed_at"]) if "assessed_at" in data else datetime.now(timezone.utc)
    if assessed.utcoffset() is None or assessed < boundary:
        raise ValueError("invalid assessment time")
    expected = data["expected"]
    if not expected or len(set(expected)) != len(expected):
        raise ValueError("expected identifiers must be unique and nonempty")
    evidence = {key: set() for key in expected}
    failures = {key: boundary for key in expected}
    records = []
    for probe in data["probes"]:
        stamp = datetime.fromisoformat(probe["at"])
        if stamp.utcoffset() is None:
            raise ValueError("timezone required")
        if stamp > assessed:
            raise ValueError("future probe timestamp")
        key = probe["id"]
        if key not in evidence or stamp <= boundary:
            continue
        if type(probe["passed"]) is not bool:
            raise ValueError("passed must be boolean")
        if not probe["passed"]:
            failures[key] = max(failures[key], stamp)
        records.append((key, stamp, probe))
    for key, stamp, probe in records:
        if stamp > failures[key] and probe["passed"] is True:
            evidence[key].add(probe["source"])
    blocked = sorted(key for key, sources in evidence.items() if len(sources) < 2)
    return {"candidate": not blocked, "blocked": blocked}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as stream:
        result = evaluate(json.load(stream))
    print(json.dumps(result, sort_keys=True))
    sys.exit(0 if result["candidate"] else 2)
