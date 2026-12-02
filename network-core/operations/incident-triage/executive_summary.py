"""AI-assisted synthetic offline executive reporting, Python 3.10+."""
import json
import sys
from communications import assess

def summarize(record):
    result = assess(record)
    evidence = record.get("restoration_evidence", {})
    if not isinstance(evidence, dict):
        raise ValueError("restoration_evidence must be an object")
    checks = ("application", "routing", "redundancy", "observation_window", "service_owner")
    missing = [key for key in checks if evidence.get(key) is not True]
    return {
        "priority": result["priority"],
        "confirmed_impact": result["draft"]["confirmed_impact"],
        "next_action": result["draft"]["next_action"],
        "unknowns": result["draft"]["unknowns"],
        "next_update": result["next_update"],
        "communication_blockers": result["blockers"],
        "restoration_blockers": missing,
        "closure_review_candidate": not missing and result["review_ready"],
        "human_approval_required": True,
    }

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        print(json.dumps(summarize(json.load(source)), indent=2))
