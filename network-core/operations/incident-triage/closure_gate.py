"""AI-assisted synthetic reference, Python 3.10+, offline only."""
import json
import sys
from executive_summary import summarize
from restoration_freshness import assess_freshness, timestamp

def evaluate(record):
    executive = summarize(record)
    evidence = record["timestamped_restoration"]
    if timestamp(evidence["as_of"]) != timestamp(record["as_of"]):
        raise ValueError("assessment clocks differ")
    if timestamp(evidence["restored_at"]) < timestamp(record["opened"]):
        raise ValueError("restoration predates incident")
    freshness = assess_freshness(evidence)
    executive["timestamped_blockers"] = freshness["blockers"]
    executive["closure_review_candidate"] = (
        executive["closure_review_candidate"] and freshness["freshness_gate_passed"]
    )
    return executive

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        print(json.dumps(evaluate(json.load(source)), indent=2))
