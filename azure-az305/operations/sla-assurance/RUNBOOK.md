# Synthetic case study: overlapping Azure dependency incidents
AI-assisted reference, not production experience.

A private DNS failure and a VM availability incident overlap. The incident commander assigns technical owners and confirms user impact before declaring P1/P2 using the local severity matrix. Record UTC start/end evidence, supplier ticket and next update time. Do not count alerts as downtime without service impact evidence.

Executive update: service affected, confirmed impact, mitigation, unresolved risks, next update time. Avoid speculative ETA. For emergency CAB record scope, approver, rollback trigger and validation probes. Restore only after independent client tests and monitoring freshness checks; hand over residual risks to BAU.

Calculate union of confirmed outage intervals using sla.py. If telemetry is incomplete, publish unknown and assign an evidence owner. Reconcile supplier SLA separately against contract terms. RCA records causal evidence, contributing factors, corrective action owners and due dates. Preserve original timestamps and rerun the calculation after approved corrections.

## Snapshot handover
Capture an explicit UTC evidence cutoff and incident IDs. Confirm customer impact with independent probes; never infer it from alert volume. For closed incidents record restoration verification before reporting compliance. For an incomplete window publish observed availability as provisional, not a final SLA. Assign the evidence owner and next update time; escalate unresolved P1/P2 impact using the local severity matrix. Preserve the original snapshot for RCA and CAB review. Re-run after approved evidence corrections.

## Partial impact handover
Synthetic case: private endpoint DNS fails for cohort A (25 users) while cohort B (75 users) remains healthy. Validate independent client probes for both groups, confirm fixed population and non-overlap with the service owner, and merge duplicate outage intervals within each cohort. Report 75% weighted availability for the full-hour fixture; do not describe it as a complete service outage. If either cohort lacks evidence, report unknown and assign an evidence owner. Incident commander records supplier escalation, next stakeholder update, emergency CAB rollback trigger and restoration probes for both cohorts. RCA retains cohort definitions and original evidence. Never infer cohort size from alert counts.
