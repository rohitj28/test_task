# FortiGate policy lifecycle assurance

AI-assisted offline engineering reference; synthetic data only. Python 3.9+; FortiOS 7.x is a design context, not verified compatibility.

## Architecture
```mermaid
flowchart LR
 A[Approved policy intent] --> B[Normalized ordered snapshot]
 B --> C[Offline overlap audit]
 C --> D[Peer review and change approval]
 D --> E[Lab verification]
 E --> F[Post-change comparison]
```
A broad users-to-apps HTTPS allow can precede and mask a narrower deny. Address objects are inputs to this workflow, not standalone engineering outcomes.

## Usage
Run `python audit.py example.json` and `python -m unittest -v` from this directory. Expected example output: rule 20 shadowed by rule 10. Exit status is not an approval gate; findings require review.

Input is an ordered JSON array of enabled/disabled rules with unique id, IPv4 source and destination CIDRs, exact ingress/egress and service labels, and accept/deny action. Normalize groups and interfaces independently before analysis. Do not treat wildcard or overlapping service labels as equivalent.

## Design and limitations
Pairwise containment detects a single earlier covering rule; partial intersections are review findings, not proof of reachability. Multiple-rule union coverage, NAT, schedules, identity, negation, IPv6, dynamic objects, wildcard interfaces and service ranges are outside scope. Same-action redundancy does not imply equivalent logging, inspection profiles or NAT. Never auto-delete a finding. Complexity O(n²); scope by policy domain for large estates.

## Operational lifecycle
Export and securely retain approved policy snapshots outside this public repository. Normalize in a controlled environment; compare findings before and after proposed change. Peer-review unexpected reachability, logging and security profiles. Validate representative permitted and denied flows in a lab, including return paths. Obtain change approval and capture baseline counters. If validation fails, restore the approved prior policy order and objects using the organization's tested rollback process; recheck flows and logging. No device access or deployment is performed here.

## Assurance
Unit tests supplied; execution status pending until independently run. No live FortiGate validation.
