"""Offline first-match IPv4 policy analysis; normalized single-CIDR rules."""
import ipaddress
import json
import sys

def audit(rules):
    parsed = []
    findings = []
    ids = set()
    for r in rules:
        if r["id"] in ids:
            raise ValueError("duplicate rule ID")
        ids.add(r["id"])
        if r["action"] not in ("accept", "deny"):
            raise ValueError("unsupported action")
        if not isinstance(r["enabled"], bool):
            raise ValueError("enabled must be boolean")
        if not r["enabled"]:
            continue
        src, dst = (ipaddress.IPv4Network(r[k]) for k in ("src", "dst"))
        for old, os, od in parsed:
            if any(old[k] != r[k] for k in ("ingress", "egress", "service")):
                continue
            if src.subnet_of(os) and dst.subnet_of(od):
                findings.append({"rule": r["id"], "earlier": old["id"],
                                 "kind": "shadowed" if old["action"] != r["action"] else "redundant"})
                break
            if src.overlaps(os) and dst.overlaps(od):
                findings.append({"rule": r["id"], "earlier": old["id"], "kind": "overlap-review"})
        parsed.append((r, src, dst))
    return findings

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(audit(json.load(f)), indent=2))
