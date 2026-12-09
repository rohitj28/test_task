# Ordered SRX probe assurance

AI-assisted synthetic reference; executable prototype, regression execution pending. Python 3.10+, normalized Junos 23.x design target, not device-certified.

Approved flow probes → named IPv4 CIDR objects → ordered zone-pair rules → first match or implicit deny → discrepancy report.

Run from this directory: `python ordered_probes.py ordered-example.json` (expected exit 1: broad deny masks approved HTTPS). Run `python -m unittest -v test_ordered_probes`. Exit 0: all supplied probes agree; 1: mismatch; 2: invalid input.

This is sampled flow evaluation, not exhaustive shadowing or reachability proof. Nested IPv4 groups using @group references are supported; no NAT, global policies, application sets, IPv6, session state or routing. Input must preserve actual policy order and zone context.

BAU: verify collection completeness and freshness independently. Escalate unexpected permits to security and unexpected denies to service ownership. For P1/P2, correlate with application evidence and recent CAB changes. Do not automatically reorder policies. Preserve approved pre-change configuration, agree rollback triggers and verify both allowed and prohibited flows after an independently approved change. No live devices or employer data.
