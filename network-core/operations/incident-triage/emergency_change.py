"""AI-assisted synthetic reference: offline emergency change review."""
import json
import sys
from datetime import datetime

def timestamp(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timezone required")
    return dt

def assess(record):
    now = timestamp(record["assessed_at"])
    start = timestamp(record["window_start"])
    end = timestamp(record["window_end"])
    if not start < end:
        raise ValueError("invalid window")
    blockers = []
    if not start <= now < end:
        blockers.append("outside_window")
    for key in ("incident_id", "change_id", "approver", "implementer",
                "rollback_plan", "validation_plan", "supplier_ticket"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            blockers.append("missing_" + key)
    if record.get("approver") == record.get("implementer"):
        blockers.append("approval_not_independent")
    for key in ("backup_verified", "impact_reviewed", "stakeholders_notified"):
        if record.get(key) is not True:
            blockers.append(key)
    if record.get("rollback_triggered") is not False:
        blockers.append("rollback_state_unresolved")
    return {"review_candidate": not blockers, "blockers": blockers,
            "human_approval_required": True}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        result = assess(json.load(source))
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["review_candidate"] else 2)
