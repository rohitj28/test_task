"""AI-assisted synthetic reference; no live supplier APIs."""
import json
import sys
from datetime import datetime

def utc(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

def review(data):
    if not isinstance(data, dict) or not {"as_of", "tickets"} <= data.keys():
        raise ValueError("export requires as_of and tickets")
    now = utc(data["as_of"])
    if not isinstance(data["tickets"], list):
        raise ValueError("tickets must be a list")
    seen = set()
    results = []
    for ticket in data["tickets"]:
        if not isinstance(ticket, dict):
            raise ValueError("ticket must be an object")
        if not {"id", "opened_at", "next_update_due"} <= ticket.keys():
            raise ValueError("ticket requires id, opened_at and next_update_due")
        key = ticket["id"]
        if not isinstance(key, str) or not key.strip() or key.strip() in seen:
            raise ValueError("invalid or duplicate ticket ID")
        key = key.strip()
        seen.add(key)
        opened = utc(ticket["opened_at"])
        deadline = utc(ticket["next_update_due"])
        if opened > now or deadline < opened:
            raise ValueError("invalid ticket chronology")
        owner = ticket.get("owner")
        if owner is not None and not isinstance(owner, str):
            raise ValueError("invalid owner")
        owner_missing = not bool(owner and owner.strip())
        reasons = []
        if owner_missing:
            reasons.append("OWNER_MISSING")
        if now >= deadline:
            reasons.append("UPDATE_DUE")
        results.append({"id": key, "owner_missing": owner_missing,
                        "reasons": reasons,
                        "update_due": now >= deadline,
                        "action": "escalate" if reasons else "track",
                        "closure_authorized": False})
    return results

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(review(json.load(f)), indent=2))
