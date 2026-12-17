"""AI-assisted synthetic reference; experimental; Python 3.11+, offline only.
Run python platform_gate.py for synthetic regression checks.
Input: JSON with samples, approved, now, optional minutes and max_gap.
Legacy Boolean evaluator is for beginner examples only; CLI requires evidence.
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

def assess_window(samples, approved, now, minutes=10, max_gap=5, min_sources=1):
    """Require each check to have continuous sampled success from approved sources.
    Synthetic timestamps must be timezone-aware; no live monitoring is performed.
    """
    if (not isinstance(now, datetime) or now.utcoffset() is None or type(minutes) is not int
            or type(max_gap) is not int or minutes <= 0 or max_gap <= 0):
        raise ValueError("invalid assessment configuration")
    if type(min_sources) is not int or min_sources < 1:
        raise ValueError("invalid source quorum")
    if not isinstance(approved, dict) or set(approved) - set(REQUIRED):
        raise ValueError("invalid approved checks")
    for sources in approved.values():
        if not isinstance(sources, list) or not all(isinstance(s, str) and s for s in sources):
            raise ValueError("invalid approved sources")
    if not isinstance(samples, list):
        raise ValueError("invalid samples")
    for row in samples:
        if (not isinstance(row, dict) or row.get("check") not in REQUIRED
                or not isinstance(row.get("source"), str) or not row["source"]
                or type(row.get("ok")) is not bool
                or not isinstance(row.get("timestamp"), str)):
            raise ValueError("invalid sample schema")
        stamp = datetime.fromisoformat(row["timestamp"])
        if stamp.utcoffset() is None or stamp > now:
            raise ValueError("invalid evidence timestamp")
    start = now - timedelta(minutes=minutes)
    gap = timedelta(minutes=max_gap)
    grouped = {name: {} for name in REQUIRED}
    for sample in samples:
        name, source = sample["check"], sample["source"]
        if name not in grouped or source not in approved.get(name, ()):
            continue
        stamp = datetime.fromisoformat(sample["timestamp"])
        if stamp.utcoffset() is None or stamp > now:
            raise ValueError("invalid evidence timestamp")
        grouped[name].setdefault(source, []).append((stamp, sample["ok"] is True))

    def stable(rows):
        rows = sorted(rows)
        prior = [r for r in rows if r[0] <= start]
        if not prior or start - prior[-1][0] > gap:
            return False
        window = [prior[-1]] + [r for r in rows if r[0] > start]
        times = [r[0] for r in window] + [now]
        return (all(ok for _, ok in window)
                and all(b-a <= gap for a,b in zip(times,times[1:]))
                and all(ok for t,ok in rows if t == window[0][0]))

    blocked = []
    diagnostics = {}
    for name, sources in grouped.items():
        combined = [row for rows in sources.values() for row in rows]
        reasons = []
        if any(not ok for stamp, ok in combined if stamp >= start):
            reasons.append("failed_probe_in_window")
        if not stable(combined):
            reasons.append("combined_stability_not_met")
        stable_count = sum(stable(rows) for rows in sources.values())
        if stable_count < min_sources:
            reasons.append("independent_quorum_not_met")
        if reasons:
            blocked.append(name)
        diagnostics[name] = {"reasons": reasons, "stable_sources": stable_count,
                             "observed_sources": len(sources)}
    return {"candidate": not blocked, "blocked": blocked, "diagnostics": diagnostics}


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
    second = [{**row, "source": "second-monitor"} for row in rows]
    dual = {name: ["synthetic-monitor", "second-monitor"] for name in REQUIRED}
    assert assess_window(rows + second, dual, now, min_sources=2)["candidate"]
    assert not assess_window(rows, dual, now, min_sources=2)["candidate"]
    assert not assess_window(rows + second + [{**second[0], "ok": False}], dual, now, min_sources=2)["candidate"]
    # Interleaved sources cannot impersonate a continuous independent source.
    split = [dict(row, source="second-monitor" if row["timestamp"] == (now-timedelta(minutes=5)).isoformat() else "synthetic-monitor") for row in rows]
    assert not assess_window(split, dual, now)["candidate"]
    assert assess_window(rows + second, dual, now)["candidate"]
    assert not assess_window(rows + second + [{**second[-1], "ok": False}], dual, now)["candidate"]
    # A failure exactly at the window boundary must not be hidden by another source.
    boundary_failure = {**second[0], "ok": False}
    older = {**rows[0], "timestamp": (now-timedelta(minutes=11)).isoformat()}
    assert not assess_window(rows + [older, boundary_failure], dual, now)["candidate"]
    assert assess_window(rows + [{**older, "ok": False}], dual, now)["candidate"]
    # A stale pre-window sample cannot establish the opening boundary.
    stale = [{**row, "timestamp": (now-timedelta(minutes=16)).isoformat()} if row["timestamp"] == (now-timedelta(minutes=10)).isoformat() else row for row in rows]
    assert not assess_window(stale, approved, now)["candidate"]
    # Reject future evidence and accept equivalent timezone offsets.
    shifted = [{**row, "timestamp": datetime.fromisoformat(row["timestamp"]).astimezone(timezone(timedelta(hours=2))).isoformat()} for row in rows]
    assert assess_window(shifted, approved, now)["candidate"]
    try:
        assess_window(rows + [{**rows[0], "timestamp": (now+timedelta(seconds=1)).isoformat()}], approved, now)
    except ValueError:
        pass
    else:
        raise AssertionError("future evidence accepted")
    for invalid in (True, 1.5, 0, -1):
        for key in ("minutes", "max_gap"):
            try:
                assess_window(rows, approved, now, **{key: invalid})
            except ValueError:
                pass
            else:
                raise AssertionError(f"invalid {key} accepted: {invalid}")
    diagnostic = assess_window(rows, dual, now, min_sources=2)["diagnostics"]
    assert all(v["reasons"] == ["independent_quorum_not_met"] for v in diagnostic.values())
    failed = assess_window(rows + [{**rows[0], "ok": False}], approved, now)
    assert "failed_probe_in_window" in failed["diagnostics"][REQUIRED[0]]["reasons"]
    for bad_rows, bad_approved in (
        (rows, {REQUIRED[0]: "synthetic-monitor"}),
        (rows + [{**rows[0], "source": "unapproved", "ok": 1}], approved),
        (rows + [{**rows[0], "source": "unapproved", "timestamp": "2027-01-01T00:00:00+00:00"}], approved),
        (rows + [{**rows[0], "check": "unknown"}], approved),
    ):
        try:
            assess_window(bad_rows, bad_approved, now)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid direct-call evidence accepted")
    for bad_now in (None, "2026-01-01", 1):
        try:
            assess_window(rows, approved, bad_now)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid evaluation time accepted")
    for bad_stamp in (None, 123, []):
        try:
            assess_window([{**rows[0], "timestamp": bad_stamp}], approved, now)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid timestamp accepted")
    print("Synthetic self-test completed")

def main(argv):
    """Exit 0 candidate, 2 blocked, 3 invalid input; no closure authorization."""
    if not argv:
        self_test()
        return 0
    try:
        if len(argv) != 1:
            raise ValueError("expected one JSON file")
        with open(argv[0], encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data["approved"], dict) or not isinstance(data["samples"], list):
            raise ValueError("invalid evidence schema")
        for sources in data["approved"].values():
            if not isinstance(sources, list) or not all(isinstance(s, str) and s for s in sources):
                raise ValueError("approved sources must be lists of names")
        for key in ("minutes", "max_gap", "min_sources"):
            if key in data and (type(data[key]) is not int or data[key] <= 0):
                raise ValueError("invalid window configuration")
        if set(data["approved"]) - set(REQUIRED):
            raise ValueError("unknown approved check")
        for row in data["samples"]:
            if (not isinstance(row, dict) or row.get("check") not in REQUIRED
                    or not isinstance(row.get("source"), str) or not row["source"]
                    or type(row.get("ok")) is not bool):
                raise ValueError("invalid sample schema")
            stamp = datetime.fromisoformat(row["timestamp"])
            if stamp.utcoffset() is None or stamp > datetime.fromisoformat(data["now"]):
                raise ValueError("invalid evidence timestamp")
        result = assess_window(data["samples"], data["approved"],
                               datetime.fromisoformat(data["now"]),
                               data.get("minutes", 10), data.get("max_gap", 5),
                               data.get("min_sources", 1))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError):
        print(json.dumps({"candidate": False, "error": "invalid evidence input"}))
        return 3
    print(json.dumps(result))
    return 0 if result["candidate"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
