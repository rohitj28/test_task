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
