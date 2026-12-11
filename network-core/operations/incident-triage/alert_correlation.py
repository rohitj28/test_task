"""AI-assisted synthetic reference; offline Python 3.10+."""
from datetime import datetime, timedelta

def correlate(events, dependencies, window_seconds=300):
    """Return candidate upstream alerts per downstream alert; never infer causality."""
    if type(window_seconds) is not int or window_seconds < 0:
        raise ValueError("invalid window")
    if not isinstance(events, list):
        raise ValueError("events must be a list")
    parsed = {}
    for event in events:
        if not isinstance(event, dict) or any(
            not isinstance(event.get(field), str) or not event[field].strip()
            for field in ("id", "node", "time")
        ):
            raise ValueError("event requires nonblank id, node and time strings")
        stamp = datetime.fromisoformat(event["time"].replace("Z", "+00:00"))
        if stamp.utcoffset() is None or event["id"] in parsed:
            raise ValueError("naive timestamp or duplicate ID")
        parsed[event["id"]] = (event, stamp)
    result = {}
    for key, (event, stamp) in parsed.items():
        upstream = set(dependencies.get(event["node"], []))
        result[key] = sorted(other for other, (candidate, earlier) in parsed.items()
                             if other != key and candidate["node"] in upstream
                             and candidate["node"] != event["node"]
                             and timedelta(0) <= stamp-earlier <= timedelta(seconds=window_seconds))
    return result
