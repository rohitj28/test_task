# Synthetic private DNS incident exercise

AI-assisted reference, not a real incident. A test order API loses access to a private endpoint following a DNS change. Monitoring recovers before application probes succeed.

1. BAU: compare expected private DNS resolution and application probes from each network segment; record UTC timestamps and telemetry freshness.
2. Triage: incident commander assesses business impact against local P1/P2 policy; assign technical lead, communications owner and supplier liaison.
3. Correlate DNS changes and application failures without assuming causation. Escalate to DNS and application owners; request supplier ticket and next update.
4. Publish the report after human review; include impact, owner, next action and update deadline. Do not expose credentials or customer identifiers.
5. Emergency CAB: record proposed rollback, approver, risk and verification plan. Restore approved DNS configuration only in an authorized environment.
6. Verify resolution, application transaction and monitoring independently; obtain service-owner approval. Missing evidence blocks closure.
7. Handover: retain timeline, supplier references, outstanding risks and next update. Calculate SLA separately using approved outage intervals and contract definitions.
8. RCA: distinguish confirmed cause from hypotheses; assign corrective actions and due dates. Review DNS change tests and monitoring coverage.

Expected sample output: 30 elapsed minutes, update due, investigating, missing service_probe and owner_approval. No deployment or live incident actions are performed.

## Communications escalation exercise

Advance the synthetic snapshot to 12:34:59 UTC: P1 update overdue, escalation false. At 12:35:00 UTC escalation becomes true. For P2 the equivalent boundary is 12:45:00 UTC. The communications owner should notify the incident commander, record the missed update and publish a reviewed update. Do not reset the deadline until an update has actually been issued. Retain the original timeline for RCA.

## Supplier coordination exercise

Use a synthetic incident opened at 12:00 UTC and supplier record `{"reference":"SYN-001","owner":"Test supplier liaison","response_due":"2026-12-10T12:20:00Z","acknowledged":false}` (use the same date for incident opening). At 12:19:59 expect no supplier escalation; at 12:20:00 expect escalation. Change acknowledgement to true and expect no supplier escalation. A deadline before opening or a string acknowledgement must be rejected. Run `python -m unittest -v` to exercise regression coverage; these expected results are not a recorded test execution.

When flagged, the liaison records the ticket, contact attempt, next response deadline and escalation owner; the commander reviews business impact and updates stakeholders. Keep the original missed deadline in the timeline. Acknowledgement is not restoration: require independent service probes, telemetry and service-owner approval. If the reporting tool fails, use a manually reviewed incident log and preserve the original snapshot. For rollback revert the relevant code commit; do not erase incident evidence. No actual supplier contact or Azure change is authorized by this exercise.

## Executive briefing exercise

Run `python executive.py example.json` and review the JSON alongside `python report.py example.json`. Use a synthetic P1 snapshot with an update deadline five minutes before `as_of`, an unacknowledged supplier whose deadline equals `as_of`, and false telemetry evidence. Expect three decisions: escalate overdue communications, escalate supplier acknowledgement, obtain missing restoration evidence. Assign each decision to a human owner and record the next update deadline. Once all evidence flags are true, the briefing requests a commander closure decision but still returns `closure_authorized: false`. Do not interpret the output as approval. If the briefing fails, use the detailed report or manual incident log; retain both the original snapshot and decision record. These are expected exercise outcomes, not test execution evidence.
