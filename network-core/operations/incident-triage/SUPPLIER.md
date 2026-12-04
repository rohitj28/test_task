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
