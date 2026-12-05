"""AI-assisted synthetic offline reference; Python 3.10+."""
import json
import sys
from error_budget import budget

def report(data):
    result = budget(data)
    status = result["status"]
    action = {"unknown": "review_evidence", "breached": "escalate_service_owner",
              "met": "continue_monitoring"}[status]
    return {"assessment": result, "recommended_action": action,
            "change_authorized": False,
            "provisional": status == "unknown"}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(report(json.load(f)), indent=2))
