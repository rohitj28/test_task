# Incident communications assurance
AI-assisted reference; synthetic data only. Python 3.10+, standard library. Maturity: implementation and regression cases supplied; execution not yet verified.

Run from this directory:
```sh
python communications.py communications-example.json
python -m unittest -v test_communications
```
Expected fixture: P1, next update 10:15 UTC, stakeholder update due, review_ready false, human approval required.

```mermaid
flowchart LR
 A[Incident record] --> B[Chronology and ownership checks]
 B --> C[Cadence and supplier checks]
 C --> D[Draft and blockers]
 D --> E[Commander review]
```

Illustrative cadence: P1 15 minutes, P2 30 minutes; replace with approved contractual rules. At the deadline an update is due, not necessarily an SLA breach. Confirm impact with service owner; assign missing roles, obtain supplier reference, distinguish confirmed facts from hypotheses. Executive update: impact, current mitigation, unknowns, next checkpoint. Never promise an unverified restoration time. Record actual dispatch separately; the draft does not send messages. Handover includes incident owner, supplier ticket, outstanding actions and next update deadline. Closure requires service-owner approval and independent restoration evidence. Emergency changes require approved CAB route and device-specific rollback. Revert this offline tool by reverting its commit; no infrastructure is changed.

Failure modes: invalid timestamps reject input; missing ownership or evidence blocks review. Upstream evidence freshness and authenticity are not validated. A nonempty supplier reference is not proof of supplier acceptance.
