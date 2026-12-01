# Synthetic case study: checkout availability and dependency alerts
AI-assisted reference, not a real incident.

At 00:50 UTC a checkout availability alert arrives; at 00:52 a dependency alert follows. Grouping identifies a candidate incident, not a root cause. Incident commander confirms user impact, affected regions, redundancy and business criticality before assigning P1/P2 under local policy. Assign technical lead and communications owner. Check independent application probes, Azure Service Health, recent changes and dependency metrics. Open supplier ticket if evidence warrants it; record owner and next update.

Stakeholder update: checkout availability under investigation; scope and cause unconfirmed; next update in 30 minutes. Executive update: business impact pending confirmation; mitigation owner assigned; no recovery ETA until evidence supports one.

Track detection, acknowledgement, mitigation and restoration separately against agreed SLA. Emergency CAB must record risk, approval, rollback trigger and validation before changes. Verify recovery using fresh independent probes and expected inventory, then obtain service-owner signoff. Handover includes open risks, supplier references and next actions. RCA distinguishes observed facts, hypotheses and confirmed causes; assign corrective actions and deadlines.
