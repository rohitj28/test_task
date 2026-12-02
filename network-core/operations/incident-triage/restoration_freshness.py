"""AI-assisted synthetic reference, Python 3.10+, offline only."""
from datetime import datetime, timedelta
import json
import sys

REQUIRED = ("application", "routing", "redundancy", "service_owner")

def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO-8601 string")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("timezone required")
    return result

def assess_freshness(record):
    now = timestamp(record["as_of"])
    restored = timestamp(record["restored_at"])
    if restored > now:
        raise ValueError("restoration cannot be in the future")
    blockers = []
    if now - restored < timedelta(minutes=30):
        blockers.append("observation_window_incomplete")
    evidence = record["evidence"]
    if not isinstance(evidence, dict):
        raise ValueError("evidence must be an object")
    for key in REQUIRED:
        item = evidence.get(key)
        if not isinstance(item, dict) or item.get("passed") is not True:
            blockers.append(key + ":missing_or_failed")
            continue
        try:
            observed = timestamp(item.get("observed_at"))
        except ValueError:
            blockers.append(key + ":invalid_timestamp")
            continue
        if observed < restored or observed > now or now - observed > timedelta(minutes=15):
            blockers.append(key + ":outside_evidence_window")
        if not isinstance(item.get("reference"), str) or not item["reference"].strip():
            blockers.append(key + ":missing_reference")
    return {"freshness_gate_passed": not blockers, "blockers": blockers,
            "human_approval_required": True}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        print(json.dumps(assess_freshness(json.load(source)), indent=2))
