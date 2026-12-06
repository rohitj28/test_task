"""AI-assisted synthetic reference; Python 3.10+, no live APIs."""
import json
import sys
from datetime import timedelta
from error_budget import budget
from sla import stamp

def evaluate(data):
    end = stamp(data["as_of"])
    target = data["target_percent"]
    if type(target) not in (int, float) or not 0 < target < 100:
        raise ValueError("target must be between 0 and 100")
    results = {}
    for minutes in (5, 60):
        start = end - timedelta(minutes=minutes)
        complete = data["coverage"].get(str(minutes)) is True
        result = budget(dict(window_start=start.isoformat(),
                             window_end=end.isoformat(), target_percent=target,
                             outages=data["outages"], evidence_complete=complete))
        results[str(minutes)] = result
    if any(x["status"] == "unknown" for x in results.values()):
        action = "review_evidence"
    elif all(x["burn_ratio"] >= 14.4 for x in results.values()):
        action = "page_service_owner"
    else:
        action = "monitor"
    return {"windows": results, "action": action, "change_authorized": False}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(evaluate(json.load(f)), indent=2))
