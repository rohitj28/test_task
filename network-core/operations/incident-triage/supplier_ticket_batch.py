"""AI-assisted synthetic reference, Python 3.11+, offline."""
from supplier_escalation import assess as assess_ticket

def assess(records):
    """Aggregate independent supplier tickets without hiding invalid evidence."""
    if not isinstance(records, list) or not records:
        raise ValueError("nonempty ticket list required")
    seen, results, errors = set(), [], []
    for index, record in enumerate(records):
        try:
            result = assess_ticket(record)
            key = result["ticket"].strip().casefold()
            if key in seen:
                raise ValueError("duplicate ticket")
            seen.add(key)
            results.append(result)
        except (ValueError, TypeError, AttributeError, OverflowError) as exc:
            errors.append({"index": index, "reason": str(exc)})
    return {"tickets": results, "errors": errors,
            "escalation_required": bool(errors) or any(r["escalation_required"] for r in results),
            "human_review_required": True}
