# Emergency CAB evidence gate

AI-assisted synthetic reference, Python 3.10+ standard library. Runtime validation pending. No live device or ticket integration.

Incident commander -> impact review -> independent approver -> evidence gate -> human emergency CAB decision -> implementation -> restoration verification.

Run `python emergency_change.py emergency-example.json` and `python -m unittest -v test_emergency_change` in this directory. Expected sample: review_candidate true, exit 0. Blocked evidence returns exit 2; malformed timestamps or missing clock fields raise errors. Treat errors as a hold.

The supplier ticket is mandatory in this illustrative supplier-dependent scenario, not a universal CAB requirement. Verify ticket and identity externally; strings are not authenticated approvals. The window is start-inclusive and end-exclusive. Never use this gate as authorization.

If backup, impact or communications evidence is absent, escalate to the incident commander. If rollback is triggered, stop and obtain human review; restore the approved baseline and verify application and routing probes. Record the decision, supplier reference and timestamps in the incident log. Revert repository commits to roll back this reference code; it does not change devices.
