# SRX pre/post change evidence gate

AI-assisted synthetic reference; executable prototype, runtime validation pending. Python 3.10+, normalized IPv4 Junos 23.x design target, not device-certified.

Architecture: immutable approved probes + before/after normalized snapshots -> existing first-match evaluator -> regression/recovery classification -> human CAB decision.

Run from this directory: `python change_gate.py change-example.json 2026-01-01T10:10:00Z approved-probes.json` (expected exit 0, HTTPS recovered); `python -m unittest -v test_change_gate`. Exit 1 indicates failed post-change probes; exit 2 invalid evidence. Approval means only the sampled offline gate passed, not actual CAB approval or production reachability.

Case: a broad deny masks HTTPS; move the narrow permit earlier while retaining an explicit negative probe. Reject changed intent, duplicate names and missing positive/negative coverage. Nested IPv4 groups are supported. NAT, IPv6 and global policy are not modeled. CLI requires an explicit trusted review timestamp; timestamps must be timezone-aware, strictly ordered, and the snapshot interval and post-change age must each be at most 900 seconds. The Python API now requires both as_of and approved_probes as keyword arguments. The CLI requires a separate approved probe JSON array. Both snapshots must match that inventory exactly by name and fields. Store approved intent under independent change control; this prototype does not authenticate the file or its approver. Legacy callers must migrate. The fixed clock above is for synthetic replay only. Timestamp checks do not authenticate evidence.

Operational runbook: obtain independently timestamped evidence and approved probe inventory; compare snapshots; stop rollout on any unresolved flow; notify security and service owners with affected probes and evidence timestamps. For an approved rollback restore the saved configuration through authorized procedures, rerun probes, verify live service independently and record CAB/incident handover. No automated deployment or live access.

Synthetic replay: changing the same source IP in both snapshots must fail against the separately supplied inventory. On failure retain all three inputs, record the change ID and notify the incident commander; do not edit approved intent to make a failed gate pass.
