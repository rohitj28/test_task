"""AI-assisted synthetic reference; no external calls."""
import json
import sys
from report import report

def executive(data):
    r = report(data)
    decisions = []
    if r["communications_escalation_required"]:
        decisions.append("Escalate overdue communications")
    elif r["update_due"]:
        decisions.append("Issue stakeholder update")
    if r["supplier_escalation_required"]:
        decisions.append("Escalate supplier acknowledgement")
    if r["missing_evidence"]:
        decisions.append("Obtain missing restoration evidence")
    else:
        decisions.append("Seek incident commander closure decision")
    return {k: r[k] for k in ("priority", "service", "impact", "owner",
        "elapsed_minutes", "status", "next_action", "next_update")} | {
        "decisions_required": decisions, "closure_authorized": False}

if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            print(json.dumps(executive(json.load(f)), indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
