# Supplier update deadline assurance
AI-assisted synthetic reference, Python 3.10+, standard library. Maturity: implemented, runtime validation pending.

Run `python supplier_review.py supplier_review.json` and `python -m unittest -v test_supplier_review` in this directory. Expected: SYN-ER-01 escalates at its deadline; SYN-VPN-02 escalates before its deadline because it lacks an owner. No closure is authorized.

Architecture: reviewed incident ticket export → fixed UTC cutoff → chronology and duplicate validation → deadline and ownership flags → human incident commander. This complements alert handover; it does not calculate contractual SLA or infer fault. Include only open tickets in the export. Update deadlines must be reviewed against the actual supplier agreement. Missing owners trigger escalation and require duty manager assignment even before a deadline. An escalation recommendation is not an automated notification. Invalid evidence must be corrected before use; empty results do not establish service health.

For a synthetic ExpressRoute degradation, confirm impact and redundancy separately, retain carrier reference and timestamps, request next update, escalate missed deadlines, and verify restoration with independent probes before closure. Rollback: revert these reference commits; retain original evidence. No live changes.

Evidence validation: tickets must be a JSON array of objects. Ticket IDs are trimmed before duplicate detection and reporting; case is preserved. Timestamps must be strings with explicit offsets; equivalent offsets compare as the same instant. Reject malformed exports or deadlines preceding opening. Retain the original export for audit and correct it before rerunning. An empty array is not proof of health.

Required export fields: `as_of` and `tickets`; each ticket requires `id`, `opened_at`, and `next_update_due`. Missing fields or non-object exports raise ValueError rather than leaking KeyError or TypeError. The optional owner remains an escalation signal, not a required field. Reject the entire batch on validation failure; do not interpret partial evidence as clearance.
