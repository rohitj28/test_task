# Service continuity versus resilience
AI-assisted reference; synthetic data only. Python 3.10+, standard library. Maturity: implementation and tests supplied; execution pending.

Run `python service_state.py degraded.json` and `python -m unittest -v test_service_state` from this directory. The degraded fixture should report service_verified=true, resilience_verified=false, state=degraded, exit 1. Healthy exits 0. Missing or stale active uplink or probes produces unverified, not proof of outage.

```mermaid
flowchart TD
 A[Normalized snapshot] --> B[Active path and fresh probes]
 A --> C[Existing dual WAN assurance]
 B --> D[Service continuity evidence]
 C --> E[Resilience evidence]
 D --> F[Incident commander review]
 E --> F
```

Synthetic S-001: primary down, backup and probes fresh. Candidate P2 subject to impact matrix; supplier liaison retains ticket ownership. Stakeholder update: service verified on backup; redundancy impaired; next update in 30 minutes. Executive update: continuity verified at one site, resilience risk remains. Do not stop the contractual SLA clock without checking its definition. Record timestamps and evidence, repeat over the approved stability window, obtain business acceptance and handover. No automatic closure or severity assignment.

Failure modes: stale observations, collector clock error, partial probe coverage, shared upstream failure. Snapshot is not a stability history or proof of all transactions. Rollback: revert this offline code commit if necessary; network rollback is separately approved through CAB. No device changes.
