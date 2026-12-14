# Enterprise Network Engineering & Automation

Public engineering references for infrastructure architects and network engineers: routing, segmentation, multivendor security and operational automation.

## Reference library
- [Routing and segmentation design, verification and rollback](docs/routing-and-segmentation.md)
- [Cisco IOS-XE](cisco/ios-xe): access switching, OSPF and BGP prefix controls
- [Cisco NX-OS](cisco/nx-os): tenant VRF and SVI
- [FortiGate policy lifecycle assurance](fortigate/policy-assurance): ordered IPv4 policy shadowing, redundancy and overlap analysis; regression tests supplied, execution pending.
  - [Collective shadowing](fortigate/policy-assurance/COLLECTIVE.md): first-match coverage.
  - [Named address and nested group assurance](fortigate/policy-assurance/OBJECTS.md): bounded resolution and collective coverage; runtime validation pending.
  - [FortiGate configuration primitives](fortigate): address objects supporting policy lifecycle workflows; not a standalone architecture.
- [Juniper SRX](juniper/srx): scoped security policy
- [Ansible](ansible): read-only Cisco inventory
- [Python](python): offline exact-prefix policy checking and unit tests

- [Offline major incident triage](operations/incident-triage): P1/P2 candidate classification, restoration gating and incident communications runbook; tests supplied, execution pending.

- [MPLS VRF isolation](routing/vrf-isolation): offline route-target and prefix reconciliation; tests supplied, execution pending.
- [WAN BAU health assurance](operations/wan-health): link inventory, telemetry freshness and restoration gating; tests supplied, execution pending.

- [Nexus vPC migration assurance](cisco/nx-os/vpc-assurance): offline peer health and VLAN intent checks; regression execution pending.

- [Meraki SD-WAN restoration assurance](meraki/sdwan-assurance): offline dual-WAN and fresh application probe verification; regression execution pending.

- [Executive incident reporting and closure review](operations/incident-triage/EXECUTIVE.md): communication ownership, supplier ticket validation and restoration attestations; regression execution pending.

- [Timestamped restoration evidence](operations/incident-triage/restoration_freshness.py): offline application, routing, redundancy and service-owner freshness gate; [Eight core regression cases](operations/incident-triage/test_restoration_freshness.py) and [four boundary cases](operations/incident-triage/test_freshness_boundaries.py) supplied; full-suite execution pending. Passing evidence is not closure approval.

- [Integrated incident closure gate](operations/incident-triage/CLOSURE.md): combines executive review and timestamped restoration checks; [synthetic input](operations/incident-triage/closure-example.json) and [regression suite](operations/incident-triage/test_closure_gate.py). Reference implementation; execution pending; human approval required.

- [Emergency CAB evidence gate](operations/incident-triage/EMERGENCY.md): independent approval evidence, change window, supplier ticket and rollback hold; eleven regression cases supplied, execution pending.

- [Supplier escalation assurance](operations/incident-triage/SUPPLIER.md): acknowledgement and update deadlines, proactive risk warnings, historical breach separation and escalation ownership; thirteen regression cases supplied, execution pending.

- [Major incident handover assurance](operations/incident-triage/HANDOVER.md): ownership, action register and stakeholder deadlines; thirteen regression cases supplied, execution pending.

- [RCA evidence completeness gate](operations/incident-triage/rca_evidence.py): offline hypothesis evidence, counterevidence, corrective action ownership and canonical deadlines; [synthetic record](operations/incident-triage/rca_example.json) and [14 regression methods](operations/incident-triage/test_rca_evidence.py) supplied, execution pending. Exit codes 0/1/2 distinguish review readiness, gaps and invalid input; human causal review remains mandatory.

- [BGP export and alternate-path assurance](routing/bgp-assurance): per-peer exact export intent, missing snapshots and approved failover paths; fifteen regression methods supplied, execution pending.

- [Dependency-aware alert correlation](operations/incident-triage/ALERT-TOPOLOGY.md): direct and transitive candidate analysis, cycle rejection and offline regression suites; execution pending. Correlation is not causal proof.

- [Synthetic correlation benchmark](operations/incident-triage/benchmark_correlation.py): deterministic offline workloads, input-spanning sampled independent reference comparison and mismatch quarantine; [eight regression methods](operations/incident-triage/test_benchmark_correlation.py) supplied, runtime validation pending. The 10,000-event guardrail is not a production capacity rating.

- [Candidate-pair resource protection](operations/incident-triage/ALERT-TOPOLOGY.md): configurable 100,000-pair default; oversized snapshots are rejected, not interpreted as healthy. [Six boundary regression cases](operations/incident-triage/test_candidate_budget.py) supplied; runtime validation pending. Manual incident triage remains mandatory on rejection.

## Engineering assurance
AI-assisted reference implementations using synthetic topologies. Device validation and full-portfolio Python test execution pending; individual suite results are noted above or in their runbooks. Platform versions are design targets, not certified compatibility. Review prerequisites, security controls, change approval and rollback before any use. No production configurations, credentials or live device access. Live Meraki integration and additional automation are planned coverage.

- [Incident SLA clock and contractual review](meraki/sdwan-assurance/SLA.md): offline elapsed time, approved pause union and breach reporting; six local unit cases passed, live validation pending.

- [Meraki service continuity](meraki/sdwan-assurance/SERVICE-STATE.md) and [sustained restoration](meraki/sdwan-assurance/STABILITY.md): distinguish service availability from resilience and human closure readiness; end-to-end regression cases supplied, execution pending.

- [WAN change-window evidence gate](operations/wan-health/MAINTENANCE-GATE.md): independent review, freshness and rollback evidence; eight regression cases supplied, execution pending.
