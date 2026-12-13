"""AI-assisted synthetic handover reference; Python 3.11+, offline."""
import argparse
import json
import sys
from assurance import assured_brief
from report import report

def handover(data, max_age_minutes=30):
    brief = assured_brief(data, max_age_minutes)
    detail = report(data)
    actions = [{"owner": data["owner"], "action": data["next_action"]}]
    if detail["supplier_escalation_required"]:
        actions.append({"owner": detail["supplier_owner"], "action": "Escalate supplier acknowledgement"})
    for key, reason in brief["evidence_gaps"].items():
        actions.append({"owner": detail["supplier_owner"] if key == "supplier" else data["owner"],
                        "action": f"Resolve {key}: {reason}"})
    return {"as_of": data["as_of"], "brief": brief, "actions": actions,
            "supplier_reference": detail["supplier_reference"],
            "next_update": detail["next_update"], "closure_authorized": False}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Synthetic shift handover")
    parser.add_argument("snapshot")
    parser.add_argument("--max-age-minutes", type=int, default=30)
    args = parser.parse_args()
    try:
        with open(args.snapshot, encoding="utf-8") as source:
            print(json.dumps(handover(json.load(source), args.max_age_minutes), indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
