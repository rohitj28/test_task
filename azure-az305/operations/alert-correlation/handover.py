"""AI-assisted synthetic reference: deterministic alert ownership handover."""
import json
import sys
from correlate import correlate

def handover(data):
    groups = correlate(data)
    owners = data["owners"]
    if not isinstance(owners, dict) or any(
        not isinstance(v, str) or not v.strip() for v in owners.values()
    ):
        raise ValueError("invalid owner inventory")
    return [{
        **group,
        "owner": owners.get(group["service"]),
        "action": ("assign_incident_owner" if group["service"] not in owners
                   else "review_availability" if group["review_required"]
                   else "review_telemetry"),
        "closure_authorized": False
    } for group in groups]

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(handover(json.load(f)), indent=2))
