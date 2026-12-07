"""AI-assisted synthetic offline reference, Python 3.10+."""
import json
import sys
from datetime import timedelta
from sla import stamp

def evaluate(data):
    cutoff = stamp(data["as_of"])
    restored = stamp(data["mitigation_at"])
    if restored > cutoff:
        raise ValueError("mitigation after cutoff")
    required = data["required_paths"]
    if not required or len(set(required)) != len(required):
        raise ValueError("unique required paths needed")
    if any(not isinstance(p, str) or not p.strip() or p != p.strip() for p in required):
        raise ValueError("invalid required path")
    for sample in data["probes"]:
        if sample["path"] not in required:
            raise ValueError("unexpected probe path")
        source = sample["source"]
        if not isinstance(source, str) or not source.strip() or source != source.strip():
            raise ValueError("invalid source identity")
        if type(sample["ok"]) is not bool:
            raise ValueError("probe status must be boolean")
    domains = data.get("source_failure_domains", {})
    if not isinstance(domains, dict) or any(
        not isinstance(v, str) or not v.strip() or v != v.strip()
        for v in domains.values()
    ):
        raise ValueError("invalid failure domain inventory")
    reasons = []
    # Require coverage in each of five consecutive one-minute buckets.
    # The final bucket includes the cutoff; earlier buckets are half-open.
    window_start = cutoff - timedelta(minutes=5)
    if restored > window_start:
        reasons.append("observation window incomplete")
    for path in required:
        samples = [s for s in data["probes"] if s["path"] == path]
        recent = [(stamp(s["at"]), s) for s in samples]
        if any(t > cutoff for t, s in recent):
            raise ValueError("future probe")
        recent = [(t,s) for t,s in recent if t >= restored and t >= cutoff-timedelta(minutes=10)]
        if any(s["ok"] is not True for t,s in recent):
            reasons.append(path + ": failed probe")
        elif any(s["source"] not in domains for t,s in recent):
            reasons.append(path + ": unknown source failure domain")
        elif len({domains[s["source"]] for t,s in recent}) < 2:
            reasons.append(path + ": insufficient independent sources")
        else:
            for minute in range(5):
                start = window_start + timedelta(minutes=minute)
                end = start + timedelta(minutes=1)
                covered = {domains[s["source"]] for t, s in recent
                           if start <= t and (t < end or (minute == 4 and t == end))}
                if len(covered) < 2:
                    reasons.append(path + ": insufficient sustained coverage")
                    break
    if data.get("monitoring_fresh") is not True:
        reasons.append("monitoring stale")
    if data.get("owner_confirmed") is not True:
        reasons.append("owner confirmation missing")
    return {"decision": "hold" if reasons else "eligible_for_manual_review",
            "reasons": reasons, "closure_authorized": False}

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(evaluate(json.load(f)), indent=2))
