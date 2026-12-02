"""AI-assisted synthetic reference; Python 3.10+, offline."""
from datetime import datetime
from service_state import classify

def gate(samples, now, window=300, max_gap=120):
    """Require ordered healthy observations spanning window, ending recently."""
    try:
        def stamp(s):
            t = datetime.fromisoformat(s.replace("Z", "+00:00"))
            if t.utcoffset() is None:
                raise ValueError("timezone required")
            return t
        end = stamp(now)
        if not samples or window <= 0 or max_gap <= 0:
            raise ValueError("invalid window or empty evidence")
        times = [stamp(s["timestamp"]) for s in samples]
        gaps = [(b-a).total_seconds() for a,b in zip(times,times[1:])]
        age = (end-times[-1]).total_seconds()
        ready = (all(0 < g <= max_gap for g in gaps)
                 and 0 <= age <= max_gap
                 and (times[-1]-times[0]).total_seconds() >= window
                 and all(classify(s["snapshot"])["resilience_verified"] for s in samples))
        return {"ready_for_review": ready, "human_approval_required": True}
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return {"ready_for_review": False, "human_approval_required": True}
