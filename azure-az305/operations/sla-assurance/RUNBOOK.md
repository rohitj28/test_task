# Synthetic case study: overlapping Azure dependency incidents
AI-assisted reference, not production experience.

A private DNS failure and a VM availability incident overlap. The incident commander assigns technical owners and confirms user impact before declaring P1/P2 using the local severity matrix. Record UTC start/end evidence, supplier ticket and next update time. Do not count alerts as downtime without service impact evidence.

Executive update: service affected, confirmed impact, mitigation, unresolved risks, next update time. Avoid speculative ETA. For emergency CAB record scope, approver, rollback trigger and validation probes. Restore only after independent client tests and monitoring freshness checks; hand over residual risks to BAU.

Calculate union of confirmed outage intervals using sla.py. If telemetry is incomplete, publish unknown and assign an evidence owner. Reconcile supplier SLA separately against contract terms. RCA records causal evidence, contributing factors, corrective action owners and due dates. Preserve original timestamps and rerun the calculation after approved corrections.
