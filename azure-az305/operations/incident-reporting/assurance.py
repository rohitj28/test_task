"""AI-assisted synthetic reference: timestamped evidence gate, offline only."""
from report import stamp
from executive import executive

def assured_brief(data, max_age_minutes=30):
    if type(max_age_minutes) is not int or max_age_minutes <= 0:
        raise ValueError("Positive integer freshness limit required")
    result = executive(data)
    now, opened = stamp(data["as_of"]), stamp(data["opened"])
    records = data.get("evidence_records", {})
    if not isinstance(records, dict):
        raise ValueError("Evidence records must be an object")
    required = ["telemetry", "service_probe", "owner_approval"]
    if data.get("supplier") is not None:
        required.append("supplier")
    gaps = {}
    for key in required:
        record = records.get(key)
        if record is None:
            gaps[key] = "missing"
            continue
        if not isinstance(record, dict) or not isinstance(record.get("reference"), str) or not record["reference"].strip():
            raise ValueError("Evidence reference required: " + key)
        observed = stamp(record["observed_at"])
        if not opened <= observed <= now:
            gaps[key] = "invalid chronology"
        elif (now-observed).total_seconds() > max_age_minutes * 60:
            gaps[key] = "stale"
        elif key == "supplier" and record.get("restored") is not True:
            gaps[key] = "supplier restoration unconfirmed"
        elif key != "supplier" and not data["verification"][key]:
            gaps[key] = "failed verification"
    result["evidence_gaps"] = gaps
    if gaps or result["status"] != "restoration candidate":
        result["status"] = "investigating"
        result["decisions_required"] = [d for d in result["decisions_required"] if d != "Seek incident commander closure decision"]
        result["decisions_required"].append("Refresh or resolve restoration evidence")
    return result

if __name__ == "__main__":
    import argparse
    import json
    import sys
    parser = argparse.ArgumentParser(description="Offline restoration evidence gate")
    parser.add_argument("snapshot")
    parser.add_argument("--max-age-minutes", type=int, default=30)
    args = parser.parse_args()
    try:
        with open(args.snapshot, encoding="utf-8") as source:
            print(json.dumps(assured_brief(json.load(source), args.max_age_minutes), indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
