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

The synthetic example should return review_ready=true, empty gaps and approval_required=true. Exit 0 means ready for human review; exit 1 means incomplete evidence; exit 2 means invalid input (including malformed JSON, missing files, invalid evidence objects or missing CLI arguments). Evidence references must resolve to nonblank textual evidence. A nonempty evidence reference is not proof of causation. Due dates must be canonical ISO calendar dates (YYYY-MM-DD); expiry is not checked.

| Failure mode | Expected response |
|---|---|
| Unknown or blank evidence reference | Exit 1; request source evidence |
| Impossible calendar date | Exit 1; correct action deadline |
| Malformed JSON or missing file | Exit 2; repair input before retrying |
| Complete evidence | Exit 0; obtain independent human approval |

For automation, capture stdout as JSON only for exits 0 and 1; route exit 2 diagnostics to the operator. Never interpret a completeness pass as incident closure. The regression suite contains 14 test methods; execution remains unverified here.

Incident commander supplies impact and timeline; engineering owner checks contradictory evidence; service owner approves the RCA and tracks action verification. Do not close a P1/P2 solely on this gate. Preserve original evidence and escalate missing evidence to the incident owner.

Rollback: revert the reference files through a normal Git commit; no infrastructure state changes.
