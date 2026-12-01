# Collective IPv4 policy coverage

AI-assisted reference, synthetic only. Python 3.9+; FortiOS 7.x normalized model, not device validated.

Run `python collective.py example.json` or `python -m unittest -v test_collective`. Input uses the existing ordered CIDR policy schema. Output lists contributing earlier rules and partial, redundant-action, shadowed-action or mixed-action-shadow findings. Rectangle subtraction tracks uncovered source/destination pairs without enumerating addresses. Exact interface and service labels only; resolve address groups separately. No NAT, schedules, identity, negation or wildcard semantics. Fragment budget fails closed with an exception; never interpret errors as clean results.

## Synthetic case study
Two /25 allow rules collectively mask a later /24 deny. Escalate suspected exposure to security incident command; confirm actual reachability and business impact before assigning P1/P2. Record owner, timeline, SLA impact and supplier ticket. Peer-review proposed order and object dependencies through CAB or emergency CAB. Validate allowed and denied flows in a lab. Roll back to approved prior snapshot if verification fails; obtain service-owner signoff and document RCA. No automatic policy changes.

Tests supplied; execution pending.
