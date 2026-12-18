# Azure change-window evidence gate

Maturity: offline reference, regression execution pending. AI-assisted; synthetic data only. Python 3.10+, standard library.

```mermaid
flowchart LR
 A[Change record] --> C[Evidence gate]
 B[Independent probe snapshots] --> C
 C --> D[Human CAB review]
 C --> E[Hold and escalate]
```

Run from this directory: `python change_gate.py change_gate.json` and `python -m unittest -v test_change_gate`.

Input: synthetic JSON with explicit offset timestamps, owner, independent reviewer, approval flag, rollback reference and route, dns, firewall checks. Output: JSON review readiness and gaps; exit 0 ready for review, 1 hold, 2 malformed input. No device or cloud calls.

Case study: a planned Azure maintenance window has all probes passing, but one snapshot is older than five minutes. Hold, request fresh evidence and inform the incident commander. A failed or missing probe is not healthy. The window end is exclusive. The five-minute threshold is illustrative, not contractual. Approval flags are attestations, not authenticated signatures.

Runbook: verify scope and change ticket, independently confirm reviewer identity, capture pre-change evidence, review rollback and service impact, then obtain human authorization. On failure stop further changes, notify stakeholders and supplier if relevant, invoke the approved rollback through the authorized operator, and verify restoration independently. Record timestamps and handover ownership. This tool never authorizes or executes changes. Revert the reference commit if its logic is unsuitable.

## Change evidence CLI verification and handover

AI-assisted synthetic reference, Python 3.10+. Run `python -m unittest -v test_gate_failure_modes test_change_gate_boundaries` from this directory (for Azure use `test_change_gate_boundaries`; for WAN use `test_maintenance_gate_boundaries`). Runtime status: pending. Exit 2 means malformed input, not an outage; exit 1 means hold; exit 0 means human review only. For a P1/P2 hold, record UTC time, change ID, business impact, incident commander, evidence gaps, supplier ticket, SLA deadline and next update. Request independent fresh probes and retain ownership until service-owner verification. Do not bypass the gate to meet a deadline. Rollback is an approved operator action; this offline tool makes no changes.
