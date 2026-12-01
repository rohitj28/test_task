# Landing zone governance evidence gate

AI-assisted reference work; synthetic data only. Maturity: implementation supplied, runtime validation pending. Python 3.10+, standard library. No Azure credentials or deployment.

```mermaid
flowchart LR
 A[Approved subscription inventory] --> C[Offline assurance]
 B[Normalized governance evidence] --> C
 C --> D[Findings and readiness]
 D --> E[Human CAB decision]
```

Run `python assure.py synthetic.json` and `python -m unittest -v` from this directory. Expected fixture result: four findings for demo-b, exit 1. Exit 0 means all modeled controls pass; exit 2 means malformed input or duplicate inventory. Seven regression cases supplied.

The input is a normalized snapshot, not raw Azure API output. Management group is the required immediate parent for this simplified model. Policy compliance and activity log export are precomputed evidence, not verified by this script. Standing Owner means an unapproved permanent Owner assignment; approved emergency exceptions must be reviewed separately. Missing fields fail closed. This does not model inherited assignments, PIM eligibility, policy exemptions, evidence freshness or diagnostic destination health. Do not use as a sole production release gate.

See [runbook](RUNBOOK.md) for evidence collection, escalation and rollback.
