# Supplier escalation assurance

AI-assisted synthetic reference; Python 3.10+, standard library only. Runtime regression execution pending; no live integrations.

## Architecture and case study

```mermaid
flowchart LR
 A[Synthetic supplier ticket] --> B[Chronology and ownership validation]
 B --> C[Acknowledgement and update clocks]
 C --> D[Duty manager review]
```

A fictional dual-WAN incident has a supplier acknowledgement at 09:10 UTC and last update at 09:20. At 10:00 the 30-minute update deadline is overdue. The engine returns update_overdue and the escalation owner.

Run from this directory: `python supplier_escalation.py supplier-example.json` (expected exit 2); `python -m unittest test_supplier_escalation`.

The input defines elapsed-minute targets, explicit timezone timestamps and accountable owners. Missing acknowledgement becomes overdue at its deadline; a late acknowledgement remains historical evidence, not an active escalation by itself. Update deadlines restart at the last recorded update. No business-hour calendars, contractual pauses, ticket closure or authentication are modelled. Invalid chronology fails closed. This is an operational contact clock, not a contractual SLA calculation.

## Runbook

Duty manager verifies supplier ticket and timestamps, requests an updated ETA, records escalation and informs incident command. Reassess after each supplier update. Do not infer service restoration from supplier acknowledgement. Preserve original evidence; rollback an erroneous assessment by correcting a copy and rerunning, never by altering the original timeline. No network changes or notifications are executed by this code.

## Proactive deadline risk

Optional integer warning_minutes defaults to 10 (range 0–10080). The active deadline is acknowledgement until acknowledged, then the next update. Remaining seconds are signed; zero is overdue. A positive remainder within the warning window is at_risk, otherwise on_track. Historical acknowledgement breaches are reported separately and do not alone trigger active escalation. At 09:40 the example is at risk with 600 seconds remaining; at 10:00 it is overdue by 600 seconds. Use this as a deterministic deadline warning, not a probabilistic restoration forecast. Duty manager should pre-alert the supplier and verify the contractual target separately. Thirteen regression cases supplied; execution pending.

## Deadline range protection

Both deadline calculations reject arithmetic outside Python's supported datetime range with ValueError identifying the affected clock. The CLI reports invalid_input and exits 2; the caller must hold automated escalation decisions and request corrected evidence. Two synthetic year-9999 regression cases exercise the acknowledgement and update paths independently. No device rollback is necessary; preserve the source ticket and rerun with corrected timestamps.
