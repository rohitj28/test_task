"""AI-assisted synthetic offline reference, Python 3.10+."""
import json
import argparse
from datetime import timedelta
from sla import stamp

def evaluate(data, *, observation_minutes=5, sampling_minutes=1):
    if (type(observation_minutes) is not int or type(sampling_minutes) is not int
            or not 1 <= sampling_minutes <= observation_minutes <= 1440
            or observation_minutes % sampling_minutes):
        raise ValueError("invalid observation policy")
    buckets = observation_minutes // sampling_minutes
    if not isinstance(data, dict) or not {"as_of", "mitigation_at", "required_paths", "probes"} <= data.keys():
        raise ValueError("restoration evidence must be an object with required fields")
    cutoff = stamp(data["as_of"])
    restored = stamp(data["mitigation_at"])
    if restored > cutoff:
        raise ValueError("mitigation after cutoff")
    required = data["required_paths"]
    if not isinstance(required, list) or not required:
        raise ValueError("unique required paths needed")
    if any(not isinstance(p, str) or not p.strip() or p != p.strip() for p in required):
        raise ValueError("invalid required path")
    if len(set(required)) != len(required):
        raise ValueError("unique required paths needed")
    if not isinstance(data["probes"], list):
        raise ValueError("probes must be a list")
    grouped = {path: [] for path in required}
    for sample in data["probes"]:
        if not isinstance(sample, dict) or not {"path", "source", "ok", "at"} <= sample.keys():
            raise ValueError("probe must be an object with path, source, ok and at")
        if not isinstance(sample["at"], str):
            raise ValueError("probe timestamp must be a string")
        if not isinstance(sample["path"], str) or sample["path"] not in grouped:
            raise ValueError("unexpected probe path")
        source = sample["source"]
        if not isinstance(source, str) or not source.strip() or source != source.strip():
            raise ValueError("invalid source identity")
        if type(sample["ok"]) is not bool:
            raise ValueError("probe status must be boolean")
        grouped[sample["path"]].append(sample)
    domains = data.get("source_failure_domains", {})
    if not isinstance(domains, dict) or any(
        not isinstance(label, str) or not label.strip() or label != label.strip()
        for pair in domains.items() for label in pair
    ):
        raise ValueError("invalid failure domain inventory")
    reasons = []
    # Require coverage in each of consecutive configured sampling buckets.
    # The final bucket includes the cutoff; earlier buckets are half-open.
    window_start = cutoff - timedelta(minutes=observation_minutes)
    if restored > window_start:
        reasons.append("observation window incomplete")
    for path in required:
        samples = grouped[path]
        recent = [(stamp(s["at"]), s) for s in samples]
        if any(t > cutoff for t, s in recent):
            raise ValueError("future probe")
        recent = [(t,s) for t,s in recent if t >= restored and t >= cutoff-timedelta(minutes=max(10, observation_minutes))]
        if any(s["ok"] is not True for t,s in recent):
            reasons.append(path + ": failed probe")
        elif any(s["source"] not in domains for t,s in recent):
            reasons.append(path + ": unknown source failure domain")
        elif len({domains[s["source"]] for t,s in recent}) < 2:
            reasons.append(path + ": insufficient independent sources")
        else:
            coverage = [set() for _ in range(buckets)]
            step = timedelta(minutes=sampling_minutes)
            for t, s in recent:
                if t < window_start:
                    continue
                # Exact cutoff belongs to the final bucket; all others are half-open.
                index = min((t - window_start) // step, buckets - 1)
                coverage[index].add(domains[s["source"]])
            if any(len(covered) < 2 for covered in coverage):
                reasons.append(path + ": insufficient sustained coverage")
    if data.get("monitoring_fresh") is not True:
        reasons.append("monitoring stale")
    if data.get("owner_confirmed") is not True:
        reasons.append("owner confirmation missing")
    return {"decision": "hold" if reasons else "eligible_for_manual_review",
            "reasons": reasons, "closure_authorized": False}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Offline restoration evidence gate")
    parser.add_argument("fixture")
    parser.add_argument("--observation-minutes", type=int, default=5)
    parser.add_argument("--sampling-minutes", type=int, default=1)
    args = parser.parse_args()
    try:
        with open(args.fixture, encoding="utf-8") as f:
            result = evaluate(json.load(f), observation_minutes=args.observation_minutes,
                              sampling_minutes=args.sampling_minutes)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
