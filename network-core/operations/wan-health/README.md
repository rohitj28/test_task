# WAN BAU freshness and inventory assurance
AI-assisted reference work; synthetic only. Python 3.11+, standard library. Maturity: implementation and tests supplied, execution pending.
```mermaid
flowchart LR
 I[Expected links] --> A[Offline assurance]
 T[Normalized WAN telemetry] --> A
 A --> R[Restoration candidate or block]
```
Run `python health.py example.json` (expected exit 1, wan-b missing) and `python -m unittest -v` (six tests supplied). Input JSON includes expected link identifiers, observations with ISO timezone timestamps and up/down/degraded states, and explicit evaluation time. Output maps every expected link to its state; only complete fresh up observations qualify. Invalid inputs raise exceptions. No Meraki API or live devices. This is a conservative dual-link recovery gate, not a service availability or root-cause estimator. Clock skew and incorrect inventory can invalidate results. Rollback: revert this tool version; no device changes.

## Supplemental restoration evidence
See [evidence gate](RESTORATION-EVIDENCE.md) for an offline two-source evidence count; experimental, not closure approval.
