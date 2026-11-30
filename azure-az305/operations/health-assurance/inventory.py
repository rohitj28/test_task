"""AI-assisted offline inventory reconciliation; Python 3.10+."""
import json
import sys
from health import evaluate

def reconcile(snapshot, inventory):
    if not isinstance(inventory, list) or not inventory:
        raise ValueError("nonempty expected inventory required")
    if any(not isinstance(x, str) or not x.strip() for x in inventory):
        raise ValueError("invalid inventory ID")
    expected = set(inventory)
    if len(expected) != len(inventory):
        raise ValueError("duplicate inventory ID")
    report = evaluate(snapshot)
    observed = {r["id"] for r in report["resources"]}
    report["missing"] = sorted(expected - observed)
    report["unexpected"] = sorted(observed - expected)
    report["restoration_candidate"] = (
        report["restoration_candidate"] and not report["missing"]
        and not report["unexpected"])
    return report

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        snapshot = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        inventory = json.load(f)
    report = reconcile(snapshot, inventory)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["restoration_candidate"] else 2)
