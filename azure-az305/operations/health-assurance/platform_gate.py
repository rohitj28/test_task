"""AI-assisted synthetic reference; experimental; Python 3.11+, offline only.
Run python platform_gate.py for synthetic regression checks.
Input: mapping of required check names to Boolean results.
Output: candidate and blocked checks. Never authorizes incident closure.
Rollback: revert this file's commit; no infrastructure changes.
"""
import json
import sys

REQUIRED = ["private_dns","private_endpoint","dependency"]

def evaluate(checks):
    blocked = [name for name in REQUIRED if checks.get(name) is not True]
    return {"candidate": not blocked, "blocked": blocked}

def self_test():
    good = dict.fromkeys(REQUIRED, True)
    assert evaluate(good)["candidate"]
    for name in REQUIRED:
        assert evaluate({**good, name: False})["blocked"] == [name]
        assert evaluate({**good, name: 1})["blocked"] == [name]
        assert evaluate({k:v for k,v in good.items() if k != name})["blocked"] == [name]
    print("10 synthetic checks passed")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        self_test()
    else:
        with open(sys.argv[1], encoding="utf-8") as stream:
            result = evaluate(json.load(stream))
        print(json.dumps(result))
        sys.exit(0 if result["candidate"] else 2)
