# Offline major incident triage
AI-assisted reference, synthetic only. Maturity: implementation and tests supplied; execution not verified. Python 3.10+, standard library.
```mermaid
flowchart LR
 A[Site A WAN] --> D[Normalized snapshot]
 B[Site B WAN] --> D
 C[Site C WAN] --> D
 D --> E[Offline triage]
 E --> F[Incident commander approval]
```
Run `python triage.py example.json` and `python -m unittest -v` from this directory. Example input models three down sites; expected priority P1-candidate, restoration_candidate false. Thresholds are illustrative, not contractual. Unknown telemetry blocks restoration; upstream collection must validate freshness and inventory completeness. A snapshot cannot establish root cause, SLA breach or sustained recovery.
## Operational runbook
Confirm business impact with service owner; correlate carrier, BGP, firewall and application evidence before assigning cause. Assign incident commander, technical lead, communications lead and supplier owner. Record UTC timestamps and next update time; communicate confirmed impact, unknowns, actions and owner without speculative ETA. Use approved emergency CAB for changes; capture pre-change state and revert via approved device-specific plan if reachability or error rates worsen. Verify service transactions, routing and redundancy over an agreed observation window; obtain service-owner signoff before closure. Record SLA clock using contractual rules and produce RCA with accountable actions. This script never changes devices or sends messages; rollback is simply reverting its version. False positives from stale snapshots and false negatives from incomplete inventory are key tradeoffs.

## Alert correlation assurance
`python -m unittest -v test_dependency_validation` exercises malformed dependency mappings, invalid windows and timestamp underflow. Run the full suite with `python -m unittest discover -v` before accepting changes. The correlation engine consumes a list of event dictionaries (id, node, timezone-aware ISO timestamp), a downstream-to-upstream dependency mapping and a nonnegative integer window in seconds. It returns sorted candidate alert IDs, not confirmed causes. Duplicate event IDs and malformed mappings fail closed with ValueError. A missing upstream alert is not evidence of upstream health.

Synthetic exercise: a WAN alert at 10:00 UTC and application alert at 10:02 UTC with a 300-second window should correlate if the application depends on the WAN. An alert at 10:08 UTC should not correlate with the 10:00 alert. Confirm dependency inventory and clock synchronization before escalation. Record the candidate relationship in the incident timeline, ask the carrier owner for independent evidence, and keep the next stakeholder update time explicit. If validation fails, quarantine the snapshot and continue manual triage; do not suppress alerts. Roll back code changes by reverting the relevant commit, then rerun regression tests. Execution evidence must be recorded separately; this documentation does not certify passing tests.

## Synthetic benchmark and acceptance gate
Run from this directory with Python 3.10+:
```sh
python -m unittest -v test_benchmark_correlation test_correlation_differential
python benchmark_correlation.py --events 0
python benchmark_correlation.py --events 1000
python benchmark_correlation.py --events 10000
```
The benchmark generates seeded UTC events, times indexed correlation over all events, then checks up to 200 evenly distributed event targets against the entire upstream event population using an independent quadratic reference. This catches cross-sample-boundary candidates but does not validate every downstream target. Output includes events, candidate_pairs, elapsed_seconds and reference_sample. Zero events must yield zero pairs; elapsed time is machine-specific. The 10,000-event ceiling is a lab guardrail, not a production SLA. Dense alert storms can still imply quadratic output; the engine rejects snapshots exceeding 100,000 candidate pairs by default. This sparse synthetic workload does not establish worst-case capacity.

| Failure | Operator response |
| --- | --- |
| Reference mismatch | Quarantine output; retain raw evidence and continue manual triage |
| Invalid count or timestamp | Reject input; correct the synthetic fixture |
| Slow execution or memory pressure | Stop the offline benchmark; reduce workload; do not suppress operational alerts |

Record Python version, host resources, command, exit status and measured output before comparing runs. Do not report a performance improvement without equivalent workloads and repeated measurements. The incident commander retains responsibility for escalation and restoration decisions. Revert the benchmark or test commit if regression is confirmed; no device rollback is required. Runtime validation remains pending until actual execution evidence is available.

## Candidate budget acceptance
Run `python -m unittest -v test_candidate_budget`. Exactly 100,000 pairs are permitted by default; larger results raise ValueError and return no partial result. A rejected snapshot is an evidence gap, not zero impact. Preserve raw alerts, assign manual triage owners by service, notify incident command and retain the next update deadline. Do not increase the limit without a measured offline capacity review. See [topology runbook](ALERT-TOPOLOGY.md).

## Supplier batch assessment CLI

See [offline CLI runbook](supplier_ticket_batch_cli.md), [implementation](supplier_ticket_batch_cli.py) and [tests](test_supplier_ticket_batch_cli.py). Experimental; execution not yet verified.

## Offline regression acceptance

See [verification runbook](VERIFICATION.md) and [runner](verify_regressions.py). Experimental; runtime evidence must be recorded separately.
