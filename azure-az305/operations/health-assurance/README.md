# Offline Azure BAU health assurance

AI-assisted reference work; synthetic data only. Maturity: implementation and regression tests supplied, execution pending. Python 3.10+, standard library.

Architecture: normalized monitoring export -> timestamp and identity validation -> health classification -> human incident commander review. No Azure API access. Run `python health.py example.json` and `python -m unittest -v` from this directory.

Input: as_of UTC timestamp and resource records with id, observed_at and state (healthy/degraded/unavailable). Output: per-resource status and age plus restoration candidate flag. Observations older than 15 minutes become unknown; future observations and duplicate IDs fail closed. Empty snapshots cannot establish recovery. The example should return false for restoration.

Runbook: compare expected inventory with monitoring export before running; missing resources are not detected by this evaluator. Check collector freshness, Azure Resource Health, application probes and dependency telemetry independently. Escalate unavailable critical services to incident command; severity requires business impact and SLA context. Record timestamps, supplier ticket, owner and next update. Do not infer root cause from health state. Before closing, obtain fresh independent service probes and service-owner approval. Rollback: revert the monitoring rule or collector change through approved CAB procedure; this script itself makes no changes.

Limitations: no live Azure validation, no alert correlation, no inventory reconciliation, no automatic severity or closure. Do not treat a restoration candidate as approval.

## Inventory-aware extension
Use `python inventory.py example.json inventory-example.json` to reconcile an independently maintained expected inventory. Missing and unexpected IDs block recovery. Exit 2 indicates blocked recovery; invalid input raises an error. See [synthetic case study](CASE-STUDY.md) and [KQL fixture](monitor-freshness.kql). Six additional regression tests supplied; execution pending. The original health.py alone still does not reconcile inventory.

## Supplemental restoration evidence
See [evidence gate](RESTORATION-EVIDENCE.md) for an offline two-source evidence count; experimental, not closure approval.

## Platform stability runbook
AI-assisted synthetic reference; experimental, Python 3.11+. [Evaluator](platform_gate.py) and [CLI regression suite](test_platform_cli.py).

Run `python -m unittest -v test_platform_cli.py` before using the offline example. Prepare a JSON file with timezone-aware `now`, `approved` mapping each required check to a list of approved source names, and `samples` containing check, source, timestamp and Boolean ok. Required checks: private_dns, private_endpoint, dependency. Use synthetic observations at 11:50, 11:55 and 12:00 UTC for each check with now at 12:00 UTC on the same date. Run `python platform_gate.py evidence.json`. Exit 0 is a restoration candidate, 2 is blocked, 3 is invalid input. Default window 10 minutes, maximum gap 5 minutes; these are demonstration thresholds, not SLA commitments.

Incident command: on blocked evidence retain incident ownership, record missing or failed checks, assign a technical owner, request fresh independent service probes and set the next stakeholder update. On invalid input investigate collector schema and clock alignment. On candidate, verify business service recovery independently and obtain service-owner approval before closure. Record evidence timestamps, supplier reference, outstanding risks and handover owner. Rollback: revert the reference commit; no live changes. Sampling cannot prove continuous availability; approved source names are not authenticated by this tool.

### Optional source quorum (experimental)

Set `min_sources: 2` in the JSON evidence input to require two distinct approved source names per check, each independently covering the full stability window. Duplicate names do not count twice. A failed probe in the combined approved evidence still blocks restoration. Default is 1 for compatibility. Names alone do not prove independent collection infrastructure; incident command must verify provenance and obtain service-owner approval. Run `python -m unittest -v test_platform_cli.py` offline. If quorum fails, request fresh evidence and retain incident ownership; do not lower the threshold merely to close an incident. Roll back by reverting the related commits, not by changing live monitoring.

### Diagnostic-driven incident escalation

The evidence CLI now emits a diagnostics object per required check, including reasons, stable_sources and observed_sources. Treat failed_probe_in_window as evidence of a failed observation, not proof of root cause; combined_stability_not_met requires checking freshness, opening evidence and sampling gaps; independent_quorum_not_met requires additional independently collected evidence. Source counts are distinct approved names with observations, not authenticated collectors. Multiple reasons may coexist. A valid candidate has empty reasons for every check. Invalid input (exit 3) has no diagnostics contract.

Synthetic P1/P2 handover: record business impact and incident severity separately from the gate, UTC evaluation window, blocked check, reason codes, evidence owner, supplier reference, SLA deadline and next stakeholder update. Assign the technical owner to collect fresh evidence; never reduce quorum to meet an SLA. Executive update: service impact, current recovery status, next action and next update time; avoid asserting root cause until RCA. After independent service-owner verification, record closure approval and retain the evidence for RCA. No live changes; rollback by reverting the documentation commit. Runtime validation of the evaluator remains pending.
