"""AI-assisted offline reference; synthetic normalized inventory only. Python 3.10+."""
import json
import sys

def assess(inventory):
    if not isinstance(inventory, dict):
        raise ValueError('inventory must be an object')
    expected = inventory['expected_subscriptions']
    if not isinstance(expected, list) or not expected or any(not isinstance(x, str) or not x.strip() for x in expected) or len(set(expected)) != len(expected):
        raise ValueError('expected subscriptions must be unique nonempty strings')
    if not isinstance(inventory['required_management_group'], str) or not inventory['required_management_group'].strip():
        raise ValueError('required management group must be nonempty')
    if not isinstance(inventory['subscriptions'], list):
        raise ValueError('subscriptions must be a list')
    findings = []
    seen = set()
    for sub in inventory["subscriptions"]:
        if not isinstance(sub, dict) or not isinstance(sub.get("id"), str) or not sub["id"].strip():
            raise ValueError("invalid subscription record")
        sid = sub["id"]
        if sid in seen:
            raise ValueError("duplicate subscription: " + sid)
        seen.add(sid)
        for field, expected in (
            ("management_group", inventory["required_management_group"]),
            ("policy_compliant", True),
            ("activity_log_export", True),
            ("standing_owner", False),
        ):
            if field not in sub or type(sub[field]) is not type(expected) or sub[field] != expected:
                findings.append({"subscription": sid, "control": field})
    for sid in sorted(set(inventory["expected_subscriptions"]) - seen):
        findings.append({"subscription": sid, "control": "missing_inventory"})
    if not inventory["expected_subscriptions"]:
        raise ValueError("expected inventory must not be empty")
    for sid in sorted(seen - set(inventory["expected_subscriptions"])):
        findings.append({"subscription": sid, "control": "unexpected_subscription"})
    return {"ready": not findings, "findings": findings}

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            result = assess(json.load(source))
        print(json.dumps(result, indent=2))
        sys.exit(0 if result["ready"] else 1)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
