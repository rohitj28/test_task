"""AI-assisted synthetic reference; Python 3.10+, offline only."""
import json
import sys

PRIVILEGED = {"Owner", "User Access Administrator", "Role Based Access Control Administrator"}

def assess(data):
    parents = data["parents"]
    target = data["target"]
    chain = set()
    scope = target
    while scope is not None:
        if scope in chain or scope not in parents:
            raise ValueError("cyclic or incomplete scope inventory")
        chain.add(scope)
        scope = parents[scope]
    findings = []
    seen = set()
    for assignment in data["assignments"]:
        aid = assignment["id"]
        if aid in seen:
            raise ValueError("duplicate assignment")
        seen.add(aid)
        scope = assignment["scope"]
        if scope not in parents:
            raise ValueError("unknown assignment scope")
        state = assignment["state"]
        if state not in {"permanent", "eligible", "active"}:
            raise ValueError("unknown assignment state")
        if scope not in chain:
            continue
        role = assignment["role"]
        if role not in PRIVILEGED and role != "Reader":
            findings.append({"id": aid, "reason": "role requires manual review"})
        elif role in PRIVILEGED:
            findings.append({"id": aid, "reason": "privileged " + state,
                             "inherited": scope != target})
    return findings

def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as handle:
            findings = assess(json.load(handle))
        print(json.dumps(findings, indent=2))
        return int(bool(findings))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
