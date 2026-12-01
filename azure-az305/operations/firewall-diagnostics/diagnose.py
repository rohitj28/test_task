"""AI-assisted offline reference; Python 3.10+. Synthetic inputs only."""
import json
import sys
from datetime import datetime, timezone
from ipaddress import ip_address

def stamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("timezone required")
    return t

def diagnose(data):
    now = stamp(data["as_of"])
    flow = data["flow"]
    key = (ip_address(flow["src"]), ip_address(flow["dst"]), flow["port"], flow["protocol"])
    if type(key[2]) is not int or not 1 <= key[2] <= 65535 or key[3] not in ("TCP", "UDP"):
        raise ValueError("invalid flow")
    matches = []
    for event in data["events"]:
        t = stamp(event["time"])
        if t > now:
            raise ValueError("future telemetry")
        candidate = (ip_address(event["src"]), ip_address(event["dst"]), event["port"], event["protocol"])
        if candidate == key and (now-t).total_seconds() <= 300:
            if event["action"] not in ("Allow", "Deny"):
                raise ValueError("unknown action")
            matches.append(event)
    actions = {e["action"] for e in matches}
    if len(actions) > 1:
        return "conflicting_evidence"
    if actions == {"Deny"}:
        return "observed_deny"
    if actions == {"Allow"}:
        return "observed_allow_not_recovery"
    return "insufficient_evidence"

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            print(json.dumps({"finding": diagnose(json.load(f))}))
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
