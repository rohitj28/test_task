"""AI-assisted synthetic evidence freshness gate; Python 3.10+, offline."""
from datetime import datetime, timezone
import json
import sys
from assure import assess

def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timezone required")
    return dt.astimezone(timezone.utc)

def gate(inventory, now, max_age=900):
    if type(max_age) is not int or max_age <= 0:
        raise ValueError("positive integer max_age required")
    now = timestamp(now)
    result = assess(inventory)
    for sub in inventory["subscriptions"]:
        try:
            age = (now - timestamp(sub.get("observed_at"))).total_seconds()
            valid = 0 <= age <= max_age
        except (ValueError, OverflowError):
            valid = False
        if not valid:
            result["findings"].append({"subscription": sub["id"], "control": "evidence_freshness"})
    result["ready"] = not result["findings"]
    return result

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            result = gate(json.load(source), sys.argv[2])
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["ready"] else 1)
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
