"""AI-assisted offline synthetic policy exemption assurance, Python 3.10+."""
import json
import sys
from freshness import gate, timestamp

def assess_exemptions(inventory, now):
    result = gate(inventory, now)
    clock = timestamp(now)
    for sub in inventory["subscriptions"]:
        records = sub.get("policy_exemptions")
        def finding(control, exemption=None):
            result["findings"].append({"subscription": sub["id"], "control": control, "exemption": exemption})
        if not isinstance(records, list) or sub.get("exemption_inventory_complete") is not True:
            finding("exemption_inventory_incomplete")
            continue
        seen = set()
        for item in records:
            if not isinstance(item, dict):
                finding("invalid_exemption")
                continue
            key = item.get("id")
            if not isinstance(key, str) or not key.strip() or key in seen:
                finding("invalid_or_duplicate_exemption")
                continue
            seen.add(key)
            if item.get("approved") is not True or not isinstance(item.get("ticket"), str) or not item["ticket"].strip():
                finding("exemption_approval", key)
            if item.get("category") not in ("Waiver", "Mitigated"):
                finding("exemption_category", key)
            try:
                if timestamp(item.get("expires_at")) <= clock:
                    finding("exemption_expired", key)
            except (ValueError, OverflowError):
                finding("exemption_expiry_invalid", key)
    result["ready"] = not result["findings"]
    return result

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            result = assess_exemptions(json.load(source), sys.argv[2])
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["ready"] else 1)
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
