"""AI-assisted offline reference; Python 3.10+, synthetic snapshots only."""
import json
import sys

def assess(snapshot):
    peers = snapshot["peers"]
    if len(peers) != 2 or len({p["name"] for p in peers}) != 2:
        raise ValueError("exactly two distinct peers required")
    issues = []
    for p in peers:
        for key in ("peer_link_up", "keepalive_up", "consistency_ok"):
            if p[key] is not True:
                issues.append(f"{p['name']}: {key} not confirmed")
        if not p["vlans"] or len(set(p["vlans"])) != len(p["vlans"]):
            raise ValueError("nonempty unique VLAN inventory required")
    if set(peers[0]["vlans"]) != set(peers[1]["vlans"]):
        issues.append("peer VLAN mismatch")
    if set(peers[0]["vlans"]) != set(snapshot["expected_vlans"]):
        issues.append("approved VLAN mismatch")
    if {p["role"] for p in peers} != {"primary", "secondary"}:
        issues.append("unexpected operational roles")
    return {"candidate": not issues, "issues": issues}

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            result = assess(json.load(f))
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["candidate"] else 1)
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        sys.exit(2)
