# SRX zone-pair assurance

AI-assisted synthetic reference, maturity: executable prototype; regression execution pending. Python 3.10+, normalized Junos 23.x design target, not device-certified.

Architecture: approved intent + independently normalized observation -> exact tuple reconciliation -> human CAB review. Run `python zone_assurance.py zone-example.json` (expected exit 1, action mismatch); run `python -m unittest -v test_zone_assurance` from this directory. Exit 0 means exact match, 1 drift, 2 invalid input.

Failure modes: missing rules, unexpected rules, reversed zones, action drift and duplicate tuples. This does not model policy ordering, address expansion, NAT, application sets, global policies or implicit deny. Empty snapshots must be independently checked for collection completeness. Never interpret a clean result as effective reachability.

BAU/CAB: collect timestamped evidence through approved read-only processes, reconcile offline, escalate unexpected permits to security ownership, confirm business impact, and retain evidence. No automated remediation. For a separately approved change, preserve the pre-change configuration, agree rollback triggers and validate application connectivity and isolation after restoration. No live device access or employer data.

- [Ordered IPv4 flow probes and named address objects](ORDERED.md): sampled first-match assurance; regression suite supplied, execution pending.

- [Nested IPv4 address groups](ADDRESS_GROUPS.md): integrated into ordered probes; rejects invalid unused objects.
- [Pre/post-change CAB gate](CHANGE_GATE.md): sampled change assurance with mandatory timestamp and independently supplied probe inventory checks in both CLI and Python API; use the explicit synthetic replay clock documented in the runbook.

Run all local regression suites with `python -m unittest discover -v` from this directory. Runtime validation pending.
