"""AI-assisted synthetic reference: Python 3.10+, normalized IPv4 SRX policies."""
import ipaddress
import json
import sys
from address_groups import expand

def evaluate(data):
    objects = expand(data["objects"])
    def networks(name):
        values = objects[name]
        if not isinstance(values, list) or not values:
            raise ValueError("empty or invalid address object")
        return [ipaddress.IPv4Network(v) for v in values]
    rules = []
    names = set()
    for r in data["rules"]:
        if r["name"] in names or r["action"] not in ("permit", "deny"):
            raise ValueError("duplicate name or unsupported action")
        names.add(r["name"])
        rules.append((r, networks(r["source"]), networks(r["destination"])))
    findings = []
    probe_names = set()
    for probe in data["probes"]:
        if not probe["name"] or probe["name"] in probe_names:
            raise ValueError("empty or duplicate probe name")
        probe_names.add(probe["name"])
        src = ipaddress.IPv4Address(probe["source"])
        dst = ipaddress.IPv4Address(probe["destination"])
        if probe["expected"] not in ("permit", "deny"):
            raise ValueError("unsupported expected action")
        action, matched = "deny", None
        for r, sources, destinations in rules:
            if (r["from_zone"] == probe["from_zone"] and
                r["to_zone"] == probe["to_zone"] and
                r["application"] in ("any", probe["application"]) and
                any(src in n for n in sources) and any(dst in n for n in destinations)):
                action, matched = r["action"], r["name"]
                break
        findings.append({"probe": probe["name"], "matched": matched,
                         "action": action, "pass": action == probe["expected"]})
    if not findings:
        raise ValueError("no probes")
    return findings

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            results = evaluate(json.load(f))
        print(json.dumps(results, indent=2))
        return int(not all(r["pass"] for r in results))
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
