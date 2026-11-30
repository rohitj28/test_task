"""AI-assisted offline reference; Python 3.10+. No Azure calls."""
import ipaddress
import json
import sys

def audit(data):
    findings = []
    for endpoint in data["endpoints"]:
        name = endpoint["fqdn"]
        expected = ipaddress.ip_address(endpoint["ip"])
        for client in endpoint["clients"]:
            answers = data["observations"].get(client, {}).get(name, [])
            if not answers:
                findings.append((client, name, "missing_answer"))
                continue
            try:
                actual = {ipaddress.ip_address(a) for a in answers}
            except ValueError:
                findings.append((client, name, "invalid_answer"))
                continue
            if actual != {expected}:
                findings.append((client, name, "unexpected_answer"))
    return findings

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        result = audit(json.load(source))
    print(json.dumps(result, indent=2))
    sys.exit(bool(result))
