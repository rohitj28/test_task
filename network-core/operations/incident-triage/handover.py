"""AI-assisted synthetic reference: offline incident handover evidence."""
import json
import sys
from emergency_change import timestamp

def assess(record):
    if not isinstance(record, dict):
        raise ValueError("expected object")
    now = timestamp(record.get("assessed_at"))
    opened = timestamp(record.get("opened_at"))
    if now < opened:
        raise ValueError("assessment predates incident")
    blockers = []
    for key in ("incident_id", "outgoing_owner", "incoming_owner", "impact", "next_action", "bridge_reference"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            blockers.append("missing_" + key)
    outgoing, incoming = record.get("outgoing_owner"), record.get("incoming_owner")
    if isinstance(outgoing, str) and isinstance(incoming, str) and outgoing.strip().casefold() == incoming.strip().casefold():
        blockers.append("same_owner")
    actions = record.get("open_actions")
    if not isinstance(actions, list):
        blockers.append("action_register_missing")
    else:
        seen = set()
        for action in actions:
            if not isinstance(action, dict) or any(
                not isinstance(action.get(k), str) or not action[k].strip()
                for k in ("id", "owner", "description")
            ):
                blockers.append("invalid_action")
                continue
            identifier = action["id"].strip().casefold()
            if identifier in seen:
                blockers.append("duplicate_action")
            seen.add(identifier)
            try:
                deadline = timestamp(action.get("due_at"))
            except ValueError:
                blockers.append("invalid_action_deadline")
                continue
            if deadline <= now:
                blockers.append("action_overdue")
    if record.get("severity") not in ("P1", "P2"):
        raise ValueError("expected P1 or P2")
    accepted = record.get("accepted_at")
    if accepted is None:
        blockers.append("acceptance_missing")
    elif not opened <= timestamp(accepted) <= now:
        raise ValueError("invalid acceptance chronology")
    due = timestamp(record.get("next_update_due"))
    if due <= now:
        blockers.append("update_due")
    if record.get("open_actions_reviewed") is not True:
        blockers.append("actions_not_reviewed")
    return {"handover_candidate": not blockers, "blockers": blockers,
            "human_confirmation_required": True}

if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected JSON file")
        with open(sys.argv[1], encoding="utf-8") as source:
            result = assess(json.load(source))
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["handover_candidate"] else 2)
    except (ValueError, OSError) as exc:
        print(json.dumps({"invalid_input": str(exc), "human_confirmation_required": True}))
        sys.exit(2)
