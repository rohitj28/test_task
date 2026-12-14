"""AI-assisted synthetic reference; Python 3.10+, offline only."""
from copy import deepcopy
from sla import stamp
from restoration_gate import evaluate
from open_incidents import assess_snapshot

def reconcile(snapshot, evidence, incident_id):
    if not isinstance(incident_id, str) or not incident_id.strip():
        raise ValueError("incident ID required")
    if evidence.get("incident_id") != incident_id:
        raise ValueError("evidence incident mismatch")
    if stamp(snapshot["as_of"]) != stamp(evidence["as_of"]):
        raise ValueError("cutoff mismatch")
    matches = [e for e in snapshot["incidents"] if e["id"] == incident_id]
    if len(matches) != 1:
        raise ValueError("incident must occur exactly once")
    event = matches[0]
    if event.get("end") is not None or event.get("impact_confirmed") is not True:
        raise ValueError("expected open confirmed incident")
    if stamp(evidence["mitigation_at"]) < stamp(event["start"]):
        raise ValueError("mitigation predates incident")
    gate = evaluate(evidence)
    baseline = assess_snapshot(snapshot)
    candidate = None
    if gate["decision"] == "eligible_for_manual_review":
        hypothetical = deepcopy(snapshot)
        selected = next(e for e in hypothetical["incidents"] if e["id"] == incident_id)
        selected["end"] = evidence["as_of"]
        selected["restoration_verified"] = False
        candidate = assess_snapshot(hypothetical)
    return {"incident_id": incident_id, "gate": gate, "baseline": baseline,
            "candidate_unapproved": candidate, "closure_authorized": False}
