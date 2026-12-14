# WAN change-window evidence gate

Maturity: offline reference, regression execution pending. AI-assisted; synthetic data only. Python 3.10+, standard library.

```mermaid
flowchart LR
 A[Change record] --> C[Evidence gate]
 B[Independent probe snapshots] --> C
 C --> D[Human CAB review]
 C --> E[Hold and escalate]
```

Run from this directory: `python maintenance_gate.py maintenance_gate.json` and `python -m unittest -v test_maintenance_gate`.

Input: synthetic JSON with explicit offset timestamps, owner, independent reviewer, approval flag, rollback reference and primary, backup, application checks. Output: JSON review readiness and gaps; exit 0 ready for review, 1 hold, 2 malformed input. No device or cloud calls.

Case study: a planned WAN maintenance window has all probes passing, but one snapshot is older than five minutes. Hold, request fresh evidence and inform the incident commander. A failed or missing probe is not healthy. The window end is exclusive. The five-minute threshold is illustrative, not contractual. Approval flags are attestations, not authenticated signatures.

Runbook: verify scope and change ticket, independently confirm reviewer identity, capture pre-change evidence, review rollback and service impact, then obtain human authorization. On failure stop further changes, notify stakeholders and supplier if relevant, invoke the approved rollback through the authorized operator, and verify restoration independently. Record timestamps and handover ownership. This tool never authorizes or executes changes. Revert the reference commit if its logic is unsuitable.
