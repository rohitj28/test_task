"""AI-assisted synthetic reference, Python 3.10+. No live calls."""
import json
import sys
from sla import assess, stamp

def assess_snapshot(data):
    """Account for open outages only through an explicit evidence cutoff."""
    cutoff = stamp(data["as_of"])
    start, end = stamp(data["window_start"]), stamp(data["window_end"])
    if not start < end or cutoff <= start:
        raise ValueError("invalid window or cutoff")
    horizon = min(cutoff, end)
    events = []
    unverified = []
    for event in data["incidents"]:
        a = stamp(event["start"])
        closed = event.get("end") is not None
        b = stamp(event["end"]) if closed else cutoff
        if b < a or (closed and b == a) or a > cutoff or b > cutoff:
            raise ValueError("invalid incident chronology")
        if a == b and start <= a < end and event.get("impact_confirmed") is not True:
            unverified.append(event["id"])
        if a >= horizon or b <= start or a == b:
            continue
        if event.get("impact_confirmed") is not True:
            unverified.append(event["id"])
            continue
        events.append({"start": a.isoformat(), "end": b.isoformat()})
        if closed and event.get("restoration_verified") is not True:
            unverified.append(event["id"])
    result = assess(dict(data, window_end=horizon.isoformat(), outages=events,
                         evidence_complete=data.get("evidence_complete") is True
                         and cutoff >= end and not unverified))
    result.update(observed_until=horizon.isoformat(),
                  provisional=cutoff < end or bool(unverified)
                  or data.get("evidence_complete") is not True,
                  review_incidents=sorted(set(unverified)))
    return result

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(assess_snapshot(json.load(f)), indent=2))
