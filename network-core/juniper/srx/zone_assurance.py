"""AI-assisted synthetic reference; Python 3.10+, normalized Junos 23.x intent.
No device access. Exact zone/address/application tuples only, not a Junos parser.
"""
import json
import sys

def assess(intent, observed):
    def index(rows):
        result = {}
        for row in rows:
            key = tuple(row[k] for k in ("from_zone", "to_zone", "source", "destination", "application"))
            if not all(isinstance(v, str) and v for v in key):
                raise ValueError("invalid tuple")
            if key in result or row["action"] not in ("permit", "deny"):
                raise ValueError("duplicate tuple or unsupported action")
            result[key] = row["action"]
        return result
    expected, actual = index(intent), index(observed)
    return {
        "missing": sorted(expected.keys() - actual.keys()),
        "unexpected": sorted(actual.keys() - expected.keys()),
        "action_mismatch": sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k]),
    }

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
        findings = assess(data["intent"], data["observed"])
        print(json.dumps(findings, indent=2))
        return int(any(findings.values()))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
