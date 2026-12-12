"""AI-assisted synthetic reference: freshness-gated supplier briefing."""
import json
import sys
from supplier_review import review, utc

def briefing(data, evaluated_at, max_age_minutes=30):
    if type(max_age_minutes) is not int or max_age_minutes <= 0:
        raise ValueError("positive integer freshness threshold required")
    rows = review(data)
    age = (utc(evaluated_at) - utc(data["as_of"])).total_seconds()
    if age < 0:
        raise ValueError("export is from the future")
    stale = age > max_age_minutes * 60
    escalations = [row for row in rows if row["action"] == "escalate"]
    return {"evidence_status": "stale" if stale else "fresh",
            "age_seconds": age, "ticket_count": len(rows),
            "escalation_count": len(escalations),
            "escalations": escalations,
            "next_action": "refresh_export" if stale else
                ("review_escalations" if escalations else "continue_monitoring"),
            "closure_authorized": False}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        print(json.dumps(briefing(json.load(source), sys.argv[2]), indent=2))
