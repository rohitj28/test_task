# Synthetic incident runbook: dual WAN degradation
AI-assisted reference; no real incident or supplier data. Example site S-001.

| Phase | Action and evidence |
|---|---|
| Detect | Correlate WAN alarms, VPN reachability and application probes; confirm observation age and affected sites. |
| Triage | Candidate P1 for widespread critical service loss; P2 for material degradation with service continuity. Apply local impact matrix and confirm with incident commander. |
| Coordinate | Assign incident commander, technical lead, communications owner and supplier liaison. Record UTC timestamps and incident reference. |
| Restore | Verify backup path and business transactions. Open supplier ticket for failed circuit; record reference, ETA and next update. |
| Change | Obtain emergency CAB approval before configuration changes; capture baseline and rollback triggers. |
| Verify | Run offline gate with fresh observations; repeat probes over an agreed stability window. Confirm business owner acceptance. |
| Close | Record SLA clock, residual risk, handover owner and RCA actions. Do not close solely on a green dashboard. |

Synthetic timeline: 09:00 UTC WAN1 down; 09:03 backup path confirmed; 09:10 supplier ticket raised; 09:40 primary returns; 09:55 stability window complete. Example elapsed time to full verification: 55 minutes; contractual SLA measurement depends on agreed clock rules.

Stakeholder update: S-001 operating on backup connectivity; application probes passing, redundancy impaired. Supplier investigating primary circuit. Next update 09:25 UTC. Executive update: service available at one synthetic site; resilience reduced; restoration owner assigned.

Rollback: if approved remediation worsens reachability or VPN stability, stop and execute the approved rollback plan, then repeat probes. The offline script never changes devices. RCA should distinguish observed facts from hypotheses and track corrective actions with owners and dates.
