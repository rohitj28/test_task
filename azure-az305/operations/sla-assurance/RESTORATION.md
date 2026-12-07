# Restoration evidence gate
AI-assisted synthetic reference; Python 3.10+; runtime validation pending.

Run `python restoration_gate.py restoration.json` and `python -m unittest -v test_restoration_gate`. Expected fixture: eligible_for_manual_review, no reasons, closure_authorized false.

Architecture: mitigation timestamp → per-path fresh probes → independent source check → monitoring and owner confirmation → manual incident commander review.

Synthetic Private DNS incident: supplier reports mitigation at 00:50 UTC; two independent client probes succeed at 00:59. The commander confirms impact has ended, records supplier ticket, residual risks, next stakeholder update and BAU owner. Any failed recent probe or missing source holds restoration. Never close automatically.

The ten-minute window and two-source minimum are illustrative policy choices, not Azure defaults. Source identities and monitoring freshness must be independently attested; this script cannot authenticate them. No live APIs. Rollback by reverting these commits, preserving evidence. CAB rollback remains separately approved.

Input contract: required path and source identifiers must be nonblank and trimmed; every probe must belong to a declared path and use a JSON Boolean status. Malformed evidence raises an error and must not be treated as clearance. Missing evidence for any declared path holds restoration. Source aliases still require external identity reconciliation.

### Monitoring independence (AI-assisted synthetic reference)
Supply `source_failure_domains` as a JSON object mapping each probe source to its reviewed failure-domain identifier, e.g. `{"client-a":"zone-a","client-b":"zone-b"}`. Unknown sources hold review; malformed domain labels are rejected. Two aliases in one domain cannot satisfy the gate. Incident command must verify shared DNS, collectors, power and network dependencies before assigning domains; labels alone do not prove independence. Missing inventory intentionally fails closed. Roll back by reverting the related engine, fixture and test changes together. Runtime validation pending.
