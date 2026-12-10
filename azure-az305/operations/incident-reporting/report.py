"""AI-assisted offline reference; synthetic inputs only."""
import json
import sys
from datetime import datetime

def stamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("Timezone required")
    return t

def report(data):
    now = stamp(data["as_of"])
    opened = stamp(data["opened"])
    due = stamp(data["next_update"])
    if opened > now or due < opened:
        raise ValueError("Invalid chronology")
    if data["priority"] not in ("P1", "P2"):
        raise ValueError("Unsupported priority")
    for key in ("service", "impact", "owner", "next_action"):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError("Missing " + key)
    evidence = data["verification"]
    if not isinstance(evidence, dict) or any(type(evidence.get(k)) is not bool for k in ("telemetry", "service_probe", "owner_approval")):
        raise ValueError("Explicit boolean evidence required")
    restored = all(evidence[k] for k in ("telemetry", "service_probe", "owner_approval"))
    overdue_seconds = max(0, (now-due).total_seconds())
    # Illustrative communications thresholds, not contractual SLA targets.
    threshold = 5 if data["priority"] == "P1" else 15
    return {"update_overdue_seconds": overdue_seconds,
            "communications_escalation_required": overdue_seconds >= threshold * 60,
            "communications_escalation_threshold_minutes": threshold,
            "priority": data["priority"], "service": data["service"],
            "impact": data["impact"], "owner": data["owner"],
            "next_action": data["next_action"], "next_update": data["next_update"],
            "update_due": now >= due, "elapsed_minutes": int((now-opened).total_seconds()//60),
            "status": "restoration candidate" if restored else "investigating",
            "missing_evidence": [k for k in ("telemetry", "service_probe", "owner_approval") if not evidence[k]]}

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            print(json.dumps(report(json.load(f)), indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
