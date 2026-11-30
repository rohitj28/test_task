# Offline major incident triage
AI-assisted reference, synthetic only. Maturity: implementation and tests supplied; execution not verified. Python 3.10+, standard library.
```mermaid
flowchart LR
 A[Site A WAN] --> D[Normalized snapshot]
 B[Site B WAN] --> D
 C[Site C WAN] --> D
 D --> E[Offline triage]
 E --> F[Incident commander approval]
```
Run `python triage.py example.json` and `python -m unittest -v` from this directory. Example input models three down sites; expected priority P1-candidate, restoration_candidate false. Thresholds are illustrative, not contractual. Unknown telemetry blocks restoration; upstream collection must validate freshness and inventory completeness. A snapshot cannot establish root cause, SLA breach or sustained recovery.
## Operational runbook
Confirm business impact with service owner; correlate carrier, BGP, firewall and application evidence before assigning cause. Assign incident commander, technical lead, communications lead and supplier owner. Record UTC timestamps and next update time; communicate confirmed impact, unknowns, actions and owner without speculative ETA. Use approved emergency CAB for changes; capture pre-change state and revert via approved device-specific plan if reachability or error rates worsen. Verify service transactions, routing and redundancy over an agreed observation window; obtain service-owner signoff before closure. Record SLA clock using contractual rules and produce RCA with accountable actions. This script never changes devices or sends messages; rollback is simply reverting its version. False positives from stale snapshots and false negatives from incomplete inventory are key tradeoffs.
