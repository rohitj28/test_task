"""AI-assisted synthetic reference; offline Python 3.10+."""
from datetime import datetime, timedelta
from bisect import bisect_left, bisect_right
from collections import defaultdict

def correlate(events, dependencies, window_seconds=300, *, max_candidate_pairs=100000):
    """Return candidate upstream alerts per downstream alert; never infer causality."""
    if type(max_candidate_pairs) is not int or max_candidate_pairs < 0:
        raise ValueError("invalid candidate pair budget")
    if type(window_seconds) is not int or window_seconds < 0:
        raise ValueError("invalid window")
    if not isinstance(dependencies, dict) or any(
        not isinstance(node, str) or not node.strip()
        or not isinstance(upstream, (list, tuple))
        or any(not isinstance(parent, str) or not parent.strip()
               for parent in upstream)
        for node, upstream in dependencies.items()
    ):
        raise ValueError("dependencies must map nonblank nodes to lists or tuples of nonblank nodes")
    try:
        window = timedelta(seconds=window_seconds)
    except OverflowError as exc:
        raise ValueError("window exceeds timedelta range") from exc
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
    by_node = defaultdict(list)
    for key, (event, stamp) in parsed.items():
        by_node[event["node"]].append((stamp, key))
    indexes = {}
    for node, entries in by_node.items():
        entries.sort()
        indexes[node] = ([stamp for stamp, _ in entries], entries)
    result = {}
    pairs = 0
    for key, (event, stamp) in parsed.items():
        upstream = set(dependencies.get(event["node"], [])) - {event["node"]}
        try:
            lower = stamp - window
        except OverflowError:
            lower = None
        matches = []
        for node in upstream:
            if node not in indexes:
                continue
            times, entries = indexes[node]
            lo = 0 if lower is None else bisect_left(times, lower)
            hi = bisect_right(times, stamp)
            pairs += hi - lo
            if pairs > max_candidate_pairs:
                raise ValueError("candidate pair budget exceeded; quarantine snapshot")
            matches.extend(entries[i][1] for i in range(lo, hi))
        result[key] = sorted(matches)
    return result
