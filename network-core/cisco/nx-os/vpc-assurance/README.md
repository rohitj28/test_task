# Nexus vPC migration assurance

AI-assisted reference work; synthetic data only. Maturity: implemented, runtime validation pending. Python 3.10+; NX-OS 10.x conceptual target, no device parser or compatibility certification.

```mermaid
flowchart LR
 A[Approved VLAN intent] --> C[Offline audit]
 B[Two peer snapshots] --> C
 C --> D[Change owner review]
```

Run `python audit.py example.json` and `python -m unittest -v` from this directory. Exit 0 means candidate only, 1 discrepancy, 2 malformed evidence. Peer-link, keepalive, consistency, VLAN and role checks are independent. Input is normalized manually; freshness, port-channel member state, orphan ports and forwarding probes are not checked. Never treat a pass as proof of restoration. No live access or writes. Rollback of this tool: revert its commit; network rollback requires an independently approved plan.
