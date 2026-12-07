# BGP export and alternate-path assurance

AI-assisted reference, synthetic IPv4 snapshots, Python 3.10+ standard library. Runtime and device validation pending.

```mermaid
flowchart LR
  I[Approved intent] --> G[Offline guard]
  A[Edge A snapshot] --> G
  B[Edge B snapshot] --> G
  G --> R[Incident review]
```

Run from this directory: `python route_guard.py example.json` and `python -m unittest -v test_route_guard`. The fixture intentionally exports an unapproved more-specific; expected exit 1 and unexpected_export finding. Exit 0 means no modeled findings, 2 means invalid input. Nineteen regression methods supplied.

Exact allowlists extend the existing single-list prefix checker to peer-specific export snapshots. Empty exports are distinct from missing snapshots. Required paths accept any approved peer; an unknown path is flagged even if an approved path exists. Input must contain strict IPv4 network prefixes and lists of peer names. Equivalent dotted-netmask and prefix-length keys are canonicalized before path lookup; duplicate canonical keys in either path map are rejected (exit 2), even if their peer lists agree. Resolve ambiguous collector records before rerunning. All export and path maps are checked for string keys and list values, including unmonitored paths; required path peers must be declared in intent and nonempty. Extra top-level fields are ignored. This is not a complete schema validator, BGP simulator, AS-path detector or proof of forwarding, convergence, per-peer snapshot freshness or service restoration.

## Operational runbook

Capture approved per-peer intent and synchronized exports and selected paths from both edges. Correlate unexpected exports with change records and affected services. Missing snapshots require collection escalation; loss of approved paths requires service impact assessment. Incident commander assigns routing owner and supplier contact; issue timed stakeholder updates. Do not infer P1/P2 solely from this checker.

For an approved rollback, restore the previous reviewed export policy or peer configuration using the platform-specific change plan and out-of-band access. Recollect both snapshots, verify application probes and redundancy independently, and obtain service-owner approval. No device commands are executed here.

## Optional snapshot age gate
Set intent.max_age_seconds to a positive integer and observed.collected_at and observed.evaluated_at to ISO 8601 timestamps with explicit offsets. The evaluation clock is supplied by the caller for reproducibility; it is not independently trusted. Age above the threshold or a future collection timestamp produces a finding. Missing or malformed timestamps produce exit 2. A stale snapshot cannot establish restoration: request a fresh collection and independent service probes before closure. This is a whole-snapshot check, not per-peer freshness or convergence measurement. Synthetic boundary, stale, future and naive timestamp tests are supplied; runtime validation pending.
