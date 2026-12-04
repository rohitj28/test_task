"""AI-assisted synthetic reference, Python 3.10+, offline only."""
import json
import sys
from freshness import gate, timestamp
from rbac_assurance import assess
from hierarchy_gate import reconcile

def readiness(data, now, max_age=900):
    result = gate(data["governance"], now, max_age)
    inventories = data["rbac"]
    expected = {s["id"] for s in data["governance"]["subscriptions"]}
    if not expected or set(inventories) != expected:
        raise ValueError("RBAC coverage must match subscription inventory")
    approved = data["approved_parents"]
    for subscription, evidence in inventories.items():
        reconcile(approved, evidence["parents"])
        if approved.get(subscription) != next(s["management_group"] for s in data["governance"]["subscriptions"] if s["id"] == subscription):
            raise ValueError("governance and approved hierarchy disagree")
        if evidence["target"] != subscription:
            raise ValueError("RBAC target mismatch")
        age = (timestamp(now) - timestamp(evidence["observed_at"])).total_seconds()
        if not 0 <= age <= max_age:
            result["findings"].append({"subscription": subscription, "control": "rbac_freshness"})
        for finding in assess(evidence):
            result["findings"].append({"subscription": subscription, "control": "rbac_review", "detail": finding})
    result["ready"] = not result["findings"]
    result["human_cab_approval_required"] = True
    return result

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: cab_readiness.py EVIDENCE.json NOW_UTC", file=sys.stderr)
        sys.exit(2)
    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            result = readiness(json.load(source), sys.argv[2])
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["ready"] else 1)
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
