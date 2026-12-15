"""AI-assisted synthetic reference work. Python 3.11+. Offline only."""
import json
import sys
from datetime import datetime

def evaluate(data):
    """Require independent successful probes after a restoration boundary."""
    boundary = datetime.fromisoformat(data["restored_at"])
    if boundary.utcoffset() is None:
        raise ValueError("timezone required")
    expected = data["expected"]
    if not expected or len(set(expected)) != len(expected):
        raise ValueError("expected identifiers must be unique and nonempty")
    evidence = {key: set() for key in expected}
    for probe in data["probes"]:
        stamp = datetime.fromisoformat(probe["at"])
        if stamp.utcoffset() is None:
            raise ValueError("timezone required")
        if probe["id"] in evidence and stamp > boundary and probe["passed"] is True:
            evidence[probe["id"]].add(probe["source"])
    blocked = sorted(key for key, sources in evidence.items() if len(sources) < 2)
    return {"candidate": not blocked, "blocked": blocked}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as stream:
        result = evaluate(json.load(stream))
    print(json.dumps(result, sort_keys=True))
    sys.exit(0 if result["candidate"] else 2)
