# Sustained restoration gate
AI-assisted reference work; synthetic data only. Python 3.10+; offline. Maturity: implementation and unit cases supplied, runtime execution pending.

```mermaid
flowchart LR
 A[Timestamped snapshots] --> B[Service and resilience classification]
 B --> C[Ordered stability window]
 C --> D[Incident commander review]
```

Call stability.gate(samples, now) with a list of objects containing timestamp (ISO 8601 with offset) and snapshot (service_state normalized input). The default requires five minutes of healthy observations with no gap exceeding two minutes, and a recent final observation. Output: ready_for_review and human_approval_required. This is sampled evidence, not proof of uninterrupted availability. Collector authenticity and clock accuracy are external prerequisites. Pass only the intended observation window; older failures in the supplied list block readiness.

Run python -m unittest -v test_stability from this directory. Eight cases isolate timing logic with a mocked classifier; integration tests remain necessary.

Synthetic P2: backup WAN sustains applications while primary circuit is repaired. After both links recover, collect fresh probes every minute for five minutes. Any failed probe resets the candidate window. Notify stakeholders that service is available but closure is pending resilience verification. Supplier owns circuit repair; incident commander owns closure and SLA evidence. Record timestamps and approved change references in the handover. If evidence fails, continue monitoring and escalate to the network lead. No device changes are performed; rollback code via an approved revert, and handle network rollback separately through CAB.

Related: [service state](SERVICE-STATE.md), [SLA clock](SLA.md), [restoration assurance](README.md).

## Integration regression
Run `python -m unittest -v test_restoration_integration` to exercise real snapshot classification without mocks. Five cases supplied; execution pending. Each synthetic snapshot is independently loaded to avoid accidental shared-state mutation. A failed observation blocks closure even when subsequent observations recover.
