"""AI-assisted offline incident triage; Python 3.10+, synthetic data only."""
import json
import sys

def triage(data):
    sites = data["sites"]
    if not isinstance(sites, list) or not sites:
        raise ValueError("nonempty site inventory required")
    seen = set()
    impacted, unknown, degraded = [], [], []
    for s in sites:
        name = s["id"]
        if not isinstance(name, str) or not name or name in seen:
            raise ValueError("invalid or duplicate site ID")
        seen.add(name)
        state = s["state"]
        if state not in ("down", "degraded", "healthy", "unknown"):
            raise ValueError("invalid state")
        if state == "down": impacted.append(name)
        if state == "unknown": unknown.append(name)
        if state == "degraded": degraded.append(name)
    critical = data["critical_service_down"]
    if type(critical) is not bool:
        raise ValueError("critical_service_down must be boolean")
    priority = "P1-candidate" if critical or len(impacted) >= 3 else (
        "P2-candidate" if impacted or degraded else (
        "investigate" if unknown else "no-impact-observed"))
    return {"priority": priority, "down": sorted(impacted),
            "degraded": sorted(degraded), "unknown": sorted(unknown),
            "restoration_candidate": not (critical or impacted or degraded or unknown),
            "approval_required": True}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(triage(json.load(f)), indent=2))
