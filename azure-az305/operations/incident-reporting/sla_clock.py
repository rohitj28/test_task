"""AI-assisted synthetic SLA reference; offline only."""
from datetime import datetime

def clock(opened, as_of, target_minutes, restored_at=None):
    def parse(value):
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if t.utcoffset() is None:
            raise ValueError("timezone required")
        return t
    if type(target_minutes) is not int or target_minutes <= 0:
        raise ValueError("positive integer target required")
    start, now = parse(opened), parse(as_of)
    end = parse(restored_at) if restored_at is not None else now
    if not start <= end <= now:
        raise ValueError("invalid chronology")
    elapsed = (end-start).total_seconds()
    remaining = target_minutes * 60 - elapsed
    return {"elapsed_seconds": elapsed, "remaining_seconds": remaining,
            "breached": remaining < 0, "stopped": restored_at is not None}
