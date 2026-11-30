"""AI-assisted synthetic Azure health snapshot evaluator; Python 3.10+."""
import json
import sys
from datetime import datetime, timezone

def timestamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("timezone required")
    return t

def evaluate(snapshot):
    now = timestamp(snapshot["as_of"])
    seen = set()
    results = []
    for row in snapshot["resources"]:
        key = row["id"]
        if not key or key in seen:
            raise ValueError("empty or duplicate resource id")
        seen.add(key)
        age = (now - timestamp(row["observed_at"])).total_seconds()
        if age < 0:
            raise ValueError("future observation")
        state = row["state"]
        if state not in {"healthy", "degraded", "unavailable"}:
            raise ValueError("invalid state")
        status = "unknown" if age > 900 else state
        results.append({"id": key, "status": status, "age_seconds": age})
    return {"resources": results, "restoration_candidate": bool(results) and all(r["status"] == "healthy" for r in results)}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(evaluate(json.load(f)), indent=2))
