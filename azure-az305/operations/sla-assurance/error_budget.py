"""AI-assisted synthetic offline reference, Python 3.10+."""
from sla import assess, stamp

def budget(data):
    result = assess(data)
    seconds = (stamp(data["window_end"]) - stamp(data["window_start"])).total_seconds()
    allowed = seconds * (100 - data["target_percent"]) / 100
    used = result["downtime_seconds"]
    return dict(allowed_seconds=allowed, consumed_seconds=used,
                remaining_seconds=allowed-used,
                burn_ratio=used/allowed if allowed else None,
                status=result["status"])
