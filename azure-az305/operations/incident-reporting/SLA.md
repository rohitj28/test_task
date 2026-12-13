# Incident SLA clock — AI-assisted synthetic reference

Maturity: executable reference, runtime validation pending. Python 3.11+, standard library only. No live services.

Save the following as `sla_clock.py` or use the companion module when available. This clock measures elapsed incident time, not contractual availability. An incident restoration candidate does not stop the clock: only an explicitly authorized restoration timestamp does.

```python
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
```

## Operational workflow

Incident snapshot → validate timestamps → calculate clock → incident commander reviews → stakeholder update. Keep the original opening timestamp across shift handovers. Do not pause for supplier delays unless an independently approved contractual policy explicitly permits it.

Synthetic P1 example: opened 12:00 UTC, current time 12:30 UTC, illustrative target 60 minutes. Expected elapsed 1800 seconds, remaining 1800 seconds, not breached. At 13:01 UTC the remaining time is -60 seconds. Exactly at the deadline is not a breach under this illustrative policy.

Failure modes: missing timezone, future restoration, invalid target, premature clock stop. Reject malformed input rather than report a healthy SLA. Rollback: revert the documentation commit; no infrastructure changes. Preserve the original incident record.
