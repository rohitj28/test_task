"""AI-assisted synthetic WAN change evidence; Python 3.10+, offline only."""
import json
import sys
from datetime import datetime

REQUIRED = ["primary","backup","application"]

def stamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    # Python 3.10 does not accept the ISO UTC Z suffix directly.
    t = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

def assess(data):
    if not isinstance(data, dict):
        raise ValueError("evidence must be an object")
    required = ("start", "end", "now", "change_id", "owner", "approver", "rollback", "approved", "checks")
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError("missing evidence fields: " + ", ".join(missing))
    start, end, now = (stamp(data[k]) for k in ("start", "end", "now"))
    if start >= end:
        raise ValueError("invalid window")
    if not all(isinstance(data[k], str) and data[k].strip()
               for k in ("change_id", "owner", "approver", "rollback")):
        raise ValueError("missing ownership or rollback")
    if not isinstance(data["approved"], bool):
        raise ValueError("approval must be boolean")
    if not isinstance(data["checks"], list):
        raise ValueError("checks must be a list")
    gaps = []
    diagnostics = []
    if not start <= now < end:
        gaps.append("outside_window")
    if data["owner"].strip().casefold() == data["approver"].strip().casefold():
        gaps.append("independent_review_required")
    if data["approved"] is not True:
        gaps.append("approval_missing")
    seen = set()
    for row in data["checks"]:
        if not isinstance(row, dict) or not isinstance(row.get("passed"), bool):
            raise ValueError("check must contain boolean passed")
        key = row.get("name")
        if not isinstance(key, str):
            raise ValueError("check name must be a string")
        if key not in REQUIRED or key in seen:
            raise ValueError("unexpected or duplicate check")
        seen.add(key)
        if "observed" not in row:
            raise ValueError("missing observed timestamp: " + key)
        age = (now - stamp(row["observed"])).total_seconds()
        if age < 0:
            raise ValueError("future evidence")
        if age > 300 or row["passed"] is not True:
            gaps.append(key + ":failed_or_stale")
            diagnostics.append({"check": key, "failed": not row["passed"],
                                "stale": age > 300, "age_seconds": age})
    gaps.extend(key + ":missing" for key in REQUIRED if key not in seen)
    return {"change_id": data["change_id"], "review_ready": not gaps,
            "gaps": gaps, "diagnostics": diagnostics, "automatic_authorization": False}

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            result = assess(json.load(f))
    except (ValueError, TypeError, KeyError, IndexError, OSError, AttributeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["review_ready"] else 1

if __name__ == "__main__":
    sys.exit(main())
