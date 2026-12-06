# RCA evidence review

AI-assisted synthetic reference work; maturity: reference, runtime validation pending.

Python 3.10+, standard library only. No device access.

```mermaid
flowchart LR
 A[Incident timeline] --> B[Evidence references]
 B --> C[Completeness gate]
 C --> D[Human causal review]
 D --> E[Corrective action verification]
```

From this directory run `python rca_evidence.py rca_example.json` and `python -m unittest -v test_rca_evidence`.

The synthetic example should return review_ready=true, empty gaps and approval_required=true. Exit 1 means incomplete evidence; malformed JSON or evidence objects may raise exceptions. A nonempty evidence reference is not proof of causation. Due dates are currently checked for presence, not format or expiry.

Incident commander supplies impact and timeline; engineering owner checks contradictory evidence; service owner approves the RCA and tracks action verification. Do not close a P1/P2 solely on this gate. Preserve original evidence and escalate missing evidence to the incident owner.

Rollback: revert the reference files through a normal Git commit; no infrastructure state changes.
