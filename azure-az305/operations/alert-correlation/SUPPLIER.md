# Supplier update deadline assurance
AI-assisted synthetic reference, Python 3.10+, standard library. Maturity: implemented, runtime validation pending.

Run `python supplier_review.py supplier_review.json` and `python -m unittest -v test_supplier_review` in this directory. Expected: SYN-ER-01 escalates at its deadline; SYN-VPN-02 escalates before its deadline because it lacks an owner. No closure is authorized.

Architecture: reviewed incident ticket export → fixed UTC cutoff → chronology and duplicate validation → deadline and ownership flags → human incident commander. This complements alert handover; it does not calculate contractual SLA or infer fault. Include only open tickets in the export. Update deadlines must be reviewed against the actual supplier agreement. Missing owners trigger escalation and require duty manager assignment even before a deadline. An escalation recommendation is not an automated notification. Invalid evidence must be corrected before use; empty results do not establish service health.

For a synthetic ExpressRoute degradation, confirm impact and redundancy separately, retain carrier reference and timestamps, request next update, escalate missed deadlines, and verify restoration with independent probes before closure. Rollback: revert these reference commits; retain original evidence. No live changes.

Evidence validation: tickets must be a JSON array of objects. Ticket IDs are trimmed before duplicate detection and reporting; case is preserved. Timestamps must be strings with explicit offsets; equivalent offsets compare as the same instant. Reject malformed exports or deadlines preceding opening. Retain the original export for audit and correct it before rerunning. An empty array is not proof of health.

Required export fields: `as_of` and `tickets`; each ticket requires `id`, `opened_at`, and `next_update_due`. Missing fields or non-object exports raise ValueError rather than leaking KeyError or TypeError. The optional owner remains an escalation signal, not a required field. Reject the entire batch on validation failure; do not interpret partial evidence as clearance.

## Incident command reason codes
The additive `reasons` array distinguishes OWNER_MISSING (assign a duty owner) and UPDATE_DUE (request a supplier update and escalate according to the agreement). Both may occur together, in that order; an empty array means track, not restored. Example: a synthetic P1 ExpressRoute ticket with neither owner nor timely update requires both actions. Include ticket ID, reason codes, accountable owner and next update in the stakeholder briefing; never infer supplier fault or authorize closure. Existing output fields remain unchanged. Regression coverage includes all four combinations; runtime validation pending.

## Freshness-gated briefing
Run `python supplier_briefing.py supplier_review.json 2026-12-12T12:00:00Z` using an evaluation timestamp at or after the export's `as_of` (adjust the example timestamp to match the fixture). The default maximum age is 30 minutes, inclusive; this is a reference threshold, not a contractual SLA. Future exports are rejected. Stale exports retain historical escalation flags but require refresh before current-state reporting. A fresh empty export does not establish restoration. Record evaluation time, evidence age, ticket count, escalation reasons and the next accountable action in the incident log. Run `python -m unittest -v test_supplier_review test_supplier_briefing`. Runtime validation pending.
