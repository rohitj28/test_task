"""AI-assisted synthetic reference: offline emergency change review."""
import json
import sys
from datetime import datetime

def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("timezone required")
    return dt

def assess(record):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    now = timestamp(record.get("assessed_at"))
    start = timestamp(record.get("window_start"))
    end = timestamp(record.get("window_end"))
    if not start < end:
        raise ValueError("invalid window")
    blockers = []
    if not start <= now < end:
        blockers.append("outside_window")
    for key in ("incident_id", "change_id", "approver", "implementer",
                "rollback_plan", "validation_plan", "supplier_ticket"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            blockers.append("missing_" + key)
    approver, implementer = record.get("approver"), record.get("implementer")
    if (isinstance(approver, str) and isinstance(implementer, str)
            and approver.strip().casefold() == implementer.strip().casefold()):
        blockers.append("approval_not_independent")
    for key in ("backup_verified", "impact_reviewed", "stakeholders_notified"):
        if record.get(key) is not True:
            blockers.append(key)
    if record.get("rollback_triggered") is not False:
        blockers.append("rollback_state_unresolved")
    return {"review_candidate": not blockers, "blockers": blockers,
            "human_approval_required": True}

if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected one JSON file")
        with open(sys.argv[1], encoding="utf-8") as source:
            result = assess(json.load(source))
    except (ValueError, OSError) as exc:
        print(json.dumps({"review_candidate": False, "human_approval_required": True,
                          "blockers": ["invalid_input"], "detail": str(exc)}))
        sys.exit(2)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["review_candidate"] else 2)
