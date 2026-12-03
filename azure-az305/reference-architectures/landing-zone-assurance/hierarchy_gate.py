"""AI-assisted synthetic reference; Python 3.10+, offline only."""
import json
import sys
from rbac_assurance import assess

def reconcile(expected, observed):
    if not expected or expected != observed:
        raise ValueError("scope hierarchy differs from approved inventory")
    for start in expected:
        seen = set()
        node = start
        while node is not None:
            if node in seen or node not in expected:
                raise ValueError("cyclic or incomplete approved hierarchy")
            seen.add(node)
            node = expected[node]

def review(data):
    evidence = data["evidence"]
    reconcile(data["approved_parents"], evidence["parents"])
    return assess(evidence)

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            findings = review(json.load(source))
        print(json.dumps(findings, indent=2))
        sys.exit(int(bool(findings)))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
