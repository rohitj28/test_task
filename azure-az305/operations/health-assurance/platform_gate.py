"""AI-assisted synthetic reference; experimental; Python 3.11+, offline only.
Run python platform_gate.py for synthetic regression checks.
Input: mapping of required check names to Boolean results.
Output: candidate and blocked checks. Never authorizes incident closure.
Rollback: revert this file's commit; no infrastructure changes.
"""
import json
import sys
from datetime import datetime, timedelta, timezone

REQUIRED = ["private_dns","private_endpoint","dependency"]

def evaluate(checks):
    blocked = [name for name in REQUIRED if checks.get(name) is not True]
    return {"candidate": not blocked, "blocked": blocked}

def assess_window(samples, approved, now, minutes=10, max_gap=5):
    """Require each check to have continuous sampled success from approved sources.
    Synthetic timestamps must be timezone-aware; no live monitoring is performed.
    """
    if now.utcoffset() is None or minutes <= 0 or max_gap <= 0:
        raise ValueError("invalid assessment configuration")
    blocked = []
    for name in REQUIRED:
        rows = []
        for sample in samples:
            if sample["check"] != name or sample["source"] not in approved.get(name, ()):
                continue
            stamp = datetime.fromisoformat(sample["timestamp"])
            if stamp.utcoffset() is None or stamp > now:
                raise ValueError("invalid evidence timestamp")
            rows.append((stamp, sample["ok"] is True))
        rows.sort()
        start = now - timedelta(minutes=minutes)
        prior = [r for r in rows if r[0] <= start]
        window = ([prior[-1]] if prior else []) + [r for r in rows if r[0] > start]
        times = [r[0] for r in window] + [now]
        if (not prior or not all(ok for _, ok in window)
                or any(b-a > timedelta(minutes=max_gap) for a,b in zip(times,times[1:]))
                or any(not ok for t,ok in rows if t == window[0][0])):
            blocked.append(name)
    return {"candidate": not blocked, "blocked": blocked}


def self_test():
    good = dict.fromkeys(REQUIRED, True)
    assert evaluate(good)["candidate"]
    for name in REQUIRED:
        assert evaluate({**good, name: False})["blocked"] == [name]
        assert evaluate({**good, name: 1})["blocked"] == [name]
        assert evaluate({k:v for k,v in good.items() if k != name})["blocked"] == [name]
    now = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    approved = {name: ["synthetic-monitor"] for name in REQUIRED}
    rows = [{"check": name, "source": "synthetic-monitor",
             "timestamp": (now-timedelta(minutes=m)).isoformat(), "ok": True}
            for name in REQUIRED for m in (10, 5, 0)]
    assert assess_window(rows, approved, now)["candidate"]
    assert not assess_window(rows, {}, now)["candidate"]
    assert not assess_window(rows[1:], approved, now)["candidate"]
    assert not assess_window(rows[:1]+rows[2:], approved, now)["candidate"]
    assert not assess_window([{**rows[0], "ok": False}]+rows[1:], approved, now)["candidate"]
    print("15 synthetic checks passed")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        self_test()
    else:
        with open(sys.argv[1], encoding="utf-8") as stream:
            result = evaluate(json.load(stream))
        print(json.dumps(result))
        sys.exit(0 if result["candidate"] else 2)
