"""AI-assisted synthetic reference, Python 3.10+. Offline CAB gate."""
import json
import sys
from datetime import datetime, timezone
from ordered_probes import evaluate

def validate_freshness(before, after, as_of, max_age_seconds=900):
    """Validate timestamp ordering against an explicit, trusted review clock."""
    def parse(value):
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.utcoffset() is None:
            raise ValueError("timezone required")
        return stamp.astimezone(timezone.utc)
    if type(max_age_seconds) is not int or max_age_seconds <= 0:
        raise ValueError("positive integer freshness limit required")
    start, end, now = map(parse, (before["captured_at"], after["captured_at"], as_of))
    if not start < end <= now:
        raise ValueError("invalid snapshot chronology")
    if (now - end).total_seconds() > max_age_seconds:
        raise ValueError("stale post-change snapshot")
    if (end - start).total_seconds() > max_age_seconds:
        raise ValueError("snapshot interval exceeds limit")

def gate(before, after, *, as_of=None, max_age_seconds=900):
    if as_of is not None:
        validate_freshness(before, after, as_of, max_age_seconds)
    def index(data):
        probes = {}
        for p in data["probes"]:
            name = p["name"]
            if name in probes:
                raise ValueError("duplicate probe: " + name)
            probes[name] = p
        return probes
    if index(before) != index(after):
        raise ValueError("probe intent changed between snapshots")
    if {p["expected"] for p in after["probes"]} != {"permit", "deny"}:
        raise ValueError("both positive and negative probes required")
    old = {r["probe"]: r for r in evaluate(before)}
    new = evaluate(after)
    return {"approved": all(r["pass"] for r in new),
            "regressions": [r["probe"] for r in new if old[r["probe"]]["pass"] and not r["pass"]],
            "unresolved": [r["probe"] for r in new if not r["pass"]],
            "recovered": [r["probe"] for r in new if not old[r["probe"]]["pass"] and r["pass"]]}

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
        result = gate(data["before"], data["after"], as_of=sys.argv[2])
        print(json.dumps(result, indent=2))
        return 0 if result["approved"] else 1
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
