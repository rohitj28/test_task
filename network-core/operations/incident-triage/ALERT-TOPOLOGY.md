# Dependency-aware alert correlation
AI-assisted reference; synthetic only. Python 3.10+ standard library. Maturity: executable implementation and regression tests supplied; device validation pending.

```mermaid
flowchart LR
 WAN --> Router --> App
```

The input maps each downstream node to its upstream dependencies. The optional transitive wrapper validates the graph, rejects cycles, expands ancestor sets and passes them to the existing time-window correlator. A missing intermediate alert does not prevent an upstream candidate. Direct-only correlation remains unchanged.

Run `python -m unittest -v test_alert_topology test_alert_correlation test_alert_boundaries` in this directory. Synthetic example: WAN alarm at 00:00 UTC, app alarm at 00:01 UTC, no router alarm. Expected app candidate: WAN alarm ID. The output is a candidate list, never causal proof.

## BAU and P1/P2 runbook
Confirm topology ownership and snapshot age. Reject cyclic graphs and escalate inventory defects. Compare candidates with carrier tickets, routing telemetry and application probes. Record confirmed impact, technical owner, next stakeholder update and evidence gaps. Do not suppress alarms or close incidents based on correlation. Verify service and redundancy independently. Roll back by using the unchanged direct correlator; no device changes occur.

Limitations: graph expansion can consume quadratic memory on dense topologies; use bounded offline inventories. Missing edges cause false negatives; obsolete edges cause false positives. No live integration or contractual SLA inference.

## Resource guardrails and schema

The transitive engine defaults to 1,000 distinct nodes (including implicit parents), 10,000 input edge entries (including duplicates), and 100,000 expanded ancestor pairs. These are synthetic lab defaults, not measured production capacity. Direct calls to expand_topology can override them with nonnegative integer keyword arguments. A limit breach raises ValueError without returning a partial graph. Split inventories only along verified dependency boundaries; otherwise escalate to the inventory owner and use direct correlation with an explicit evidence-gap note.

Events must be a list of dictionaries with nonblank string id, node and time fields. IDs must be unique and timestamps timezone-aware ISO 8601. The correlation window is a nonnegative integer in seconds. Do not treat a rejected snapshot as evidence of healthy service.

Regression command: `python -m unittest -v test_alert_topology test_event_schema test_alert_correlation test_alert_boundaries`. Record the actual result before promoting maturity.

## Indexed correlation and operational evidence

The correlator groups alerts by node, sorts timezone-aware timestamps, and uses binary searches for the inclusive interval [event time minus window, event time]. Candidate IDs are sorted; future alerts and same-node dependencies are excluded. Index construction costs O(E log E) in the worst case for E events; lookup cost depends on dependency fan-out and matching output size. Dense alert storms can still generate quadratic output. No measured performance claim is made.

Synthetic P1 exercise: WAN alarm at 00:00 UTC, application alarm at 00:05 UTC, unrelated alarm at 00:05 UTC, and WAN recovery alarm at 00:05:01 UTC. With a 300-second window, the first WAN alarm is a candidate, not the future recovery or unrelated alarm. Incident command should assign a network owner, confirm application impact independently, record supplier ticket and next update deadline, and retain the original alert evidence. If correlation fails, revert to manual timestamp and dependency review; never suppress or close alerts automatically.

## Candidate output exhaustion
The direct correlator accepts keyword-only `max_candidate_pairs` (default 100000, nonnegative integer). It counts matching pairs before allocating each matching group; exceeding the budget raises ValueError. Duplicate dependencies do not multiply pairs. This is an output bound, not a total memory or CPU bound. The transitive wrapper uses the direct engine default unless explicitly extended.

Synthetic exercise: 317 WAN and 317 application alarms at the same UTC instant imply 100489 pairs. Reject the snapshot, retain raw evidence and independently verify service impact. Incident commander assigns manual triage, records the evidence gap and next update deadline, and escalates capacity review to the monitoring owner. Partition only where dependencies are verified independent. Never interpret rejection as restoration or suppress alarms. Rollback is a normal Git revert; no live changes. Run `python -m unittest -v test_candidate_budget` and record actual exit status before promotion.
