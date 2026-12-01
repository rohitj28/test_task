# Named address assurance
AI-assisted synthetic reference; Python 3.9+, standard library. Runtime validation pending.
Run from this directory: `python objects.py objects-example.json` and `python -m unittest -v test_objects`.

```mermaid
flowchart LR
 A[Named objects and groups] --> B[Bounded recursive resolution]
 B --> C[Normalized CIDRs]
 C --> D[Collective first-match rectangle subtraction]
 D --> E[Human change review]
```

Input is ordered rules with lists of named source/destination objects, static IPv4 CIDR object map and nested group map. Output identifies original policy IDs and effective contributors. Example expects rule 30 shadowed by 10 and 20. Unknown objects, cycles, IPv6 and budget exhaustion abort the audit; never interpret an exception as a clean result. Exact ingress/egress/service only; no NAT, negation, schedules, FQDN or dynamic objects. Normalize vendor exports independently; not a FortiOS parser.

## Synthetic incident runbook
During BAU compare approved policy intent to offline snapshots. If an unexpected allow exposes a restricted service, preserve evidence and escalate to security and incident command; classify P1/P2 based on verified impact. Notify service owner and supplier with policy IDs, scope, evidence gaps and next update time. Record SLA impact separately from exposure duration. Emergency CAB must approve any remediation; this tool never changes devices. Rollback is restoration of the approved policy snapshot by authorized engineers, with independent positive and negative traffic tests and monitoring verification. Record restoration time, owner signoff, handover and RCA; track corrective actions and policy expiry. Revert this reference code using a normal Git revert if required.
