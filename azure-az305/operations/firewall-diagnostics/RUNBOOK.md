# Synthetic hybrid connectivity incident

AI-assisted case study, not an actual employer incident. A private application loses connectivity after a routing change. Firewall network-rule evidence shows a deny for the expected flow.

1. BAU: confirm diagnostic ingestion, UTC clock, firewall resource scope, effective routes and DNS resolution.
2. Incident command: assess actual service impact before assigning P1/P2; appoint technical lead, communications owner and timeline recorder. Open supplier ticket if WAN evidence warrants it.
3. Investigate: compare approved policy and effective route, validate return path and application probe; distinguish deny from missing telemetry. Preserve original evidence.
4. Emergency CAB: document proposed minimal change, risk, approver, implementation window and explicit rollback trigger. No automatic policy modification.
5. Stakeholder update: impact, known evidence, unknowns, actions, owner and next update time. Record SLA impact from verified service outage intervals, not log count.
6. Restore: require independent application probe, DNS and routing checks, fresh telemetry and service-owner approval. Roll back authorised change if probes fail or impact expands.
7. Handover and RCA: record chronology, change IDs, supplier evidence, contributing factors, monitoring gaps, accountable actions and due dates.

No live infrastructure is accessed by this reference.
