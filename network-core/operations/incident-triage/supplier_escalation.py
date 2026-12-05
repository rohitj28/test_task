"""AI-assisted synthetic reference; offline supplier deadline assessment."""
import json
import sys
from datetime import timedelta
from emergency_change import timestamp

def assess(record):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    opened = timestamp(record.get("opened_at"))
    now = timestamp(record.get("assessed_at"))
    if now < opened:
        raise ValueError("assessment predates ticket")
    for key in ("ticket", "owner", "escalation_owner"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError("missing " + key)
    def minutes(key):
        value = record.get(key)
        if type(value) is not int or not 1 <= value <= 10080:
            raise ValueError("invalid " + key)
        return timedelta(minutes=value)
    def deadline(start, interval, label):
        try:
            return start + interval
        except OverflowError as exc:
            raise ValueError("deadline outside supported range: " + label) from exc
    ack_due = deadline(opened, minutes("ack_minutes"), "ack")
    update_interval = minutes("update_minutes")
    def event(key):
        value = record.get(key)
        if value is None:
            return None
        dt = timestamp(value)
        if not opened <= dt <= now:
            raise ValueError("invalid chronology: " + key)
        return dt
    ack = event("acknowledged_at")
    update = event("last_update_at")
    if update is not None and (ack is None or update < ack):
        raise ValueError("update precedes acknowledgement")
    update_due = deadline(update or ack, update_interval, "update") if ack else None
    flags = []
    if ack is None and now >= ack_due:
        flags.append("ack_overdue")
    if ack is not None and ack > ack_due:
        flags.append("ack_late")
    if update_due is not None and now >= update_due:
        flags.append("update_overdue")
    active_due = ack_due if ack is None else update_due
    remaining_seconds = (active_due - now).total_seconds()
    warning = record.get("warning_minutes", 10)
    if type(warning) is not int or not 0 <= warning <= 10080:
        raise ValueError("invalid warning_minutes")
    risk = ("overdue" if remaining_seconds <= 0 else
            "at_risk" if remaining_seconds <= warning * 60 else "on_track")
    return {"active_deadline": active_due.isoformat(),
            "remaining_seconds": remaining_seconds, "deadline_risk": risk,
            "historical_breaches": [f for f in flags if f == "ack_late"],
            "ticket": record["ticket"], "flags": flags,
            "escalation_required": any(f.endswith("overdue") for f in flags),
            "escalation_owner": record["escalation_owner"],
            "ack_due": ack_due.isoformat(),
            "next_update_due": update_due.isoformat() if update_due else None,
            "human_review_required": True}

if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected one JSON file")
        with open(sys.argv[1], encoding="utf-8") as source:
            result = assess(json.load(source))
        print(json.dumps(result, indent=2))
        sys.exit(2 if result["escalation_required"] else 0)
    except (ValueError, OSError, OverflowError) as exc:
        print(json.dumps({"invalid_input": str(exc), "human_review_required": True}))
        sys.exit(2)
