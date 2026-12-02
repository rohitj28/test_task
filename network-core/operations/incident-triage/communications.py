"""AI-assisted synthetic offline incident communications assurance, Python 3.10+."""
import json
import sys
from datetime import datetime, timedelta

def timestamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

def assess(data):
    now = timestamp(data["as_of"])
    opened = timestamp(data["opened"])
    priority = data["priority"]
    if priority not in ("P1", "P2") or opened > now:
        raise ValueError("invalid priority or incident chronology")
    cadence = timedelta(minutes={"P1": 15, "P2": 30}[priority])
    roles = ("commander", "technical", "communications", "supplier")
    owners = data.get("owners", {})
    if not isinstance(owners, dict):
        raise ValueError("owners must be an object")
    missing = [r for r in roles if not isinstance(owners.get(r), str) or not owners[r].strip()]
    last = timestamp(data["last_update"]) if data.get("last_update") else opened
    if not opened <= last <= now:
        raise ValueError("update outside incident chronology")
    due = last + cadence
    supplier = data.get("supplier_required")
    if type(supplier) is not bool:
        raise ValueError("supplier_required must be boolean")
    blockers = ["missing owner: " + r for r in missing]
    if supplier and (not isinstance(data.get("supplier_ticket"), str) or not data["supplier_ticket"].strip()):
        blockers.append("supplier ticket missing")
    if now >= due:
        blockers.append("stakeholder update due")
    for field in ("confirmed_impact", "next_action", "unknowns"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            blockers.append("missing " + field)
    return {"priority": priority, "next_update": due.isoformat(),
            "blockers": blockers, "review_ready": not blockers,
            "draft": {k: data.get(k) for k in ("confirmed_impact", "next_action", "unknowns")},
            "human_approval_required": True}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(assess(json.load(f)), indent=2))
