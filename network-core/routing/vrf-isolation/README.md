# MPLS L3VPN VRF isolation assurance

AI-assisted reference implementation; synthetic data only. Maturity: implemented, regression execution pending. Python 3.11+, standard library.

```mermaid
flowchart LR
 I[Approved VRF intent] --> A[Offline comparison]
 O[Normalized PE snapshot] --> A
 A --> R[Findings and engineer review]
```

Run from this directory: `python audit.py example.json` (expected exit 1, two unexpected findings); `python -m unittest -v` (six tests supplied). Clean comparisons exit 0; invalid inputs fail with an exception. Input is normalized JSON with exact prefixes and route-target strings per VRF. Output is a list of VRF, field, discrepancy and value.

This is not a live MPLS control-plane parser. It does not establish forwarding isolation, validate route-target syntax, distinguish VPNv4 paths, or prove reachability. Snapshot completeness and freshness require independent verification.

## Synthetic case study and runbook

A change adds an unintended import target to blue; an unrelated documentation prefix appears. Compare approved intent and current snapshots, preserve evidence, confirm impact with service owners and escalate suspected cross-tenant exposure through security and incident command. Freeze related changes; obtain emergency CAB approval before any rollback. Restore the last approved route-target configuration using platform-specific procedures and supplier coordination. Recollect snapshots and independently validate positive and negative reachability, then seek service-owner sign-off. Never apply changes from this script. Record timeline, SLA impact, root cause and preventive controls.
