"""AI-assisted synthetic reference: weighted cohort availability, Python 3.10+."""
import json
import sys
from sla import assess

def assess_cohorts(data):
    """Cohorts must be mutually exclusive, exhaustive and fixed during the window."""
    cohorts = data["cohorts"]
    if not cohorts:
        raise ValueError("cohorts required")
    seen = set()
    total = 0
    weighted = 0
    unknown = []
    results = {}
    for cohort in cohorts:
        name, weight = cohort["id"], cohort["population"]
        if not isinstance(name, str) or not name or name in seen:
            raise ValueError("invalid or duplicate cohort ID")
        if type(weight) is not int or weight <= 0:
            raise ValueError("population must be a positive integer")
        seen.add(name)
        result = assess(dict(data, outages=cohort["outages"],
                             evidence_complete=cohort.get("evidence_complete") is True))
        total += weight
        weighted += weight * result["availability_percent"]
        results[name] = result
        if result["status"] == "unknown":
            unknown.append(name)
    availability = weighted / total
    complete = data.get("evidence_complete") is True and not unknown
    return dict(observed_weighted_availability_percent=availability,
                status=("met" if availability >= data["target_percent"] else "breached")
                if complete else "unknown", review_cohorts=sorted(unknown),
                cohort_results=results)

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(assess_cohorts(json.load(f)), indent=2))
