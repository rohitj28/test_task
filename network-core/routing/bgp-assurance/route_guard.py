"""AI-assisted offline reference; synthetic snapshots only."""
import ipaddress
import json
import sys

def assess(intent, observed):
    """Exact per-peer export allowlists and required alternate path checks."""
    def prefix(value):
        return str(ipaddress.IPv4Network(value, strict=True))
    def mapping(value):
        if not isinstance(value, dict) or any(not isinstance(k, str) or not k.strip() for k in value):
            raise ValueError("expected mapping with nonempty string keys")
        return value

    def strings(value):
        if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
            raise ValueError("expected list of nonempty strings")
        return value

    for snapshot in (intent, observed):
        mapping(snapshot)
        for routes in mapping(snapshot["exports"]).values():
            for p in strings(routes):
                prefix(p)
    normalized = []
    for snapshot, key in ((intent, "required_paths"), (observed, "paths")):
        paths = {}
        for p, peers in mapping(snapshot[key]).items():
            p = prefix(p)
            if p in paths:
                raise ValueError("duplicate canonical path prefix: " + p)
            paths[p] = peers
            strings(peers)
            if snapshot is intent and (not peers or set(peers) - set(intent["exports"])):
                raise ValueError("required paths must reference declared peers")
        normalized.append(paths)
    required, actual_paths = normalized
    allowed = {peer: {prefix(p) for p in routes} for peer, routes in intent["exports"].items()}
    findings = []
    for peer in sorted(set(allowed) | set(observed["exports"])):
        if peer not in observed["exports"]:
            findings.append(["missing_export_snapshot", peer])
            continue
        if peer not in allowed:
            findings.append(["unknown_peer", peer])
        for p in sorted({prefix(p) for p in observed["exports"][peer]} - allowed.get(peer, set())):
            findings.append(["unexpected_export", peer, p])
    for p, peers in sorted(required.items()):
        p = prefix(p)
        actual = actual_paths.get(p, [])
        if not isinstance(actual, list) or any(not isinstance(x, str) for x in actual):
            raise ValueError("paths must be lists of peer names")
        if not set(actual).intersection(peers):
            findings.append(["no_approved_path", p])
        if set(actual) - set(peers):
            findings.append(["unapproved_path", p])
    # Optional collector timestamps; both fields required when enabled.
    if "max_age_seconds" in intent:
        from datetime import datetime, timezone
        limit = intent["max_age_seconds"]
        if type(limit) is not int or limit <= 0:
            raise ValueError("max_age_seconds must be a positive integer")
        def stamp(key):
            value = datetime.fromisoformat(observed[key].replace("Z", "+00:00"))
            if value.tzinfo is None:
                raise ValueError("timestamps require UTC offsets")
            return value.astimezone(timezone.utc)
        age = (stamp("evaluated_at") - stamp("collected_at")).total_seconds()
        if age < 0:
            findings.append(["future_snapshot"])
        elif age > limit:
            findings.append(["stale_snapshot"])
    return findings

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
        findings = assess(data["intent"], data["observed"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps({"findings": findings}))
    return int(bool(findings))

if __name__ == "__main__":
    sys.exit(main())
