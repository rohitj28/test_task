"""AI-assisted synthetic reference: offline RCA evidence completeness, Python 3.10+."""
import argparse
import json
import sys
from datetime import date

def assess(record):
    """Return deterministic gaps; completeness is not proof of causation."""
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    gaps = []
    evidence = record.get("evidence", {})
    if not isinstance(evidence, dict):
        raise ValueError("evidence must be an object")
    for key in ("impact", "timeline", "hypothesis", "counterevidence"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            gaps.append("missing:" + key)
    refs = record.get("hypothesis_evidence", [])
    if not isinstance(refs, list) or not refs or any(
        not isinstance(ref, str) or not ref.strip()
        or not isinstance(evidence.get(ref), str) or not evidence[ref].strip()
        for ref in refs
    ):
        gaps.append("unsubstantiated:hypothesis")
    actions = record.get("actions", [])
    if not isinstance(actions, list) or not actions:
        gaps.append("missing:actions")
    else:
        for index, action in enumerate(actions):
            if not isinstance(action, dict) or any(
                not isinstance(action.get(key), str) or not action[key].strip()
                for key in ("owner", "due", "verification")
            ):
                gaps.append(f"incomplete:action:{index}")
                continue
            try:
                due = date.fromisoformat(action["due"])
                if due.isoformat() != action["due"]:
                    raise ValueError("noncanonical date")
            except ValueError:
                gaps.append(f"invalid:action_due:{index}")
    return {"review_ready": not gaps, "gaps": gaps, "approval_required": True}

def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline RCA completeness gate")
    parser.add_argument("record", help="Synthetic JSON record")
    args = parser.parse_args(argv)
    try:
        with open(args.record, encoding="utf-8") as source:
            result = assess(json.load(source))
    except (OSError, ValueError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["review_ready"] else 1

if __name__ == "__main__":
    sys.exit(main())
