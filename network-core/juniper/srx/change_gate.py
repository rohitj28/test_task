"""AI-assisted synthetic reference, Python 3.10+. Offline CAB gate."""
import json
import sys
from ordered_probes import evaluate

def gate(before, after):
    def index(data):
        probes = {}
        for p in data["probes"]:
            name = p["name"]
            if name in probes:
                raise ValueError("duplicate probe: " + name)
            probes[name] = p
        return probes
    if index(before) != index(after):
        raise ValueError("probe intent changed between snapshots")
    if {p["expected"] for p in after["probes"]} != {"permit", "deny"}:
        raise ValueError("both positive and negative probes required")
    old = {r["probe"]: r for r in evaluate(before)}
    new = evaluate(after)
    return {"approved": all(r["pass"] for r in new),
            "regressions": [r["probe"] for r in new if old[r["probe"]]["pass"] and not r["pass"]],
            "unresolved": [r["probe"] for r in new if not r["pass"]],
            "recovered": [r["probe"] for r in new if not old[r["probe"]]["pass"] and r["pass"]]}

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
        result = gate(data["before"], data["after"])
        print(json.dumps(result, indent=2))
        return 0 if result["approved"] else 1
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
