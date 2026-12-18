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

## Platform stability runbook
AI-assisted synthetic reference; experimental, Python 3.11+. [Evaluator](platform_gate.py) and [CLI regression suite](test_platform_cli.py).

Run `python -m unittest -v test_platform_cli.py` before using the offline example. Prepare a JSON file with timezone-aware `now`, `approved` mapping each required check to a list of approved source names, and `samples` containing check, source, timestamp and Boolean ok. Required checks: bgp, primary_circuit, secondary_circuit. Use synthetic observations at 11:50, 11:55 and 12:00 UTC for each check with now at 12:00 UTC on the same date. Run `python platform_gate.py evidence.json`. Exit 0 is a restoration candidate, 2 is blocked, 3 is invalid input. Default window 10 minutes, maximum gap 5 minutes; these are demonstration thresholds, not SLA commitments.

Incident command: on blocked evidence retain incident ownership, record missing or failed checks, assign a technical owner, request fresh independent service probes and set the next stakeholder update. On invalid input investigate collector schema and clock alignment. On candidate, verify business service recovery independently and obtain service-owner approval before closure. Record evidence timestamps, supplier reference, outstanding risks and handover owner. Rollback: revert the reference commit; no live changes. Sampling cannot prove continuous availability; approved source names are not authenticated by this tool.

### Optional source quorum (experimental)

Set `min_sources: 2` in the JSON evidence input to require two distinct approved source names per check, each independently covering the full stability window. Duplicate names do not count twice. A failed probe in the combined approved evidence still blocks restoration. Default is 1 for compatibility. Names alone do not prove independent collection infrastructure; incident command must verify provenance and obtain service-owner approval. Run `python -m unittest -v test_platform_cli.py` offline. If quorum fails, request fresh evidence and retain incident ownership; do not lower the threshold merely to close an incident. Roll back by reverting the related commits, not by changing live monitoring.

### Boundary evidence and incident handover

A failed approved probe at the opening boundary blocks recovery even when another source reports success. A failure before the window may be superseded by a later healthy sample. Record the UTC window, approved source names, failed checks, circuit supplier reference, incident owner and next update in the handover. Confirm independent application reachability before requesting closure. Synthetic example: a BGP probe fails at 11:50 UTC while circuit probes succeed; retain incident ownership at 12:00 UTC and collect a fresh stability window. No live changes are required. Runtime verification remains pending.

### Diagnostic-driven incident escalation

The evidence CLI now emits a diagnostics object per required check, including reasons, stable_sources and observed_sources. Treat failed_probe_in_window as evidence of a failed observation, not proof of root cause; combined_stability_not_met requires checking freshness, opening evidence and sampling gaps; independent_quorum_not_met requires additional independently collected evidence. Source counts are distinct approved names with observations, not authenticated collectors. Multiple reasons may coexist. A valid candidate has empty reasons for every check. Invalid input (exit 3) has no diagnostics contract.

Synthetic P1/P2 handover: record business impact and incident severity separately from the gate, UTC evaluation window, blocked check, reason codes, evidence owner, supplier reference, SLA deadline and next stakeholder update. Assign the technical owner to collect fresh evidence; never reduce quorum to meet an SLA. Executive update: service impact, current recovery status, next action and next update time; avoid asserting root cause until RCA. After independent service-owner verification, record closure approval and retain the evidence for RCA. No live changes; rollback by reverting the documentation commit. Runtime validation of the evaluator remains pending.

## Change evidence CLI verification and handover

AI-assisted synthetic reference, Python 3.10+. Run `python -m unittest -v test_gate_failure_modes test_maintenance_gate_boundaries` from this directory (for Azure use `test_change_gate_boundaries`; for WAN use `test_maintenance_gate_boundaries`). Runtime status: pending. Exit 2 means malformed input, not an outage; exit 1 means hold; exit 0 means human review only. For a P1/P2 hold, record UTC time, change ID, business impact, incident commander, evidence gaps, supplier ticket, SLA deadline and next update. Request independent fresh probes and retain ownership until service-owner verification. Do not bypass the gate to meet a deadline. Rollback is an approved operator action; this offline tool makes no changes.
