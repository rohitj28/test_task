"""AI-assisted offline reference; Python 3.11+, synthetic inputs only."""
import json
import sys
from ipaddress import ip_network

def audit(intent, observed):
    """Compare exact per-VRF prefixes and route-target import/export intent."""
    if set(intent) != set(observed):
        raise ValueError("VRF inventory mismatch")
    findings = []
    for vrf, expected in sorted(intent.items()):
        actual = observed[vrf]
        for field in ("prefixes", "imports", "exports"):
            def normalize(values):
                if not isinstance(values, list):
                    raise ValueError("expected list")
                return {str(ip_network(v, strict=True)) if field == "prefixes" else v for v in values}
            want, got = normalize(expected[field]), normalize(actual[field])
            for value in sorted(got - want):
                findings.append([vrf, field, "unexpected", value])
            for value in sorted(want - got):
                findings.append([vrf, field, "missing", value])
    return findings

if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        data = json.load(f)
    findings = audit(data["intent"], data["observed"])
    print(json.dumps(findings, indent=2))
    sys.exit(1 if findings else 0)
