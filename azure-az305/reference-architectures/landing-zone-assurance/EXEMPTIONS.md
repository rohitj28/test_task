# Policy exemption lifecycle assurance

AI-assisted reference work; synthetic data only. Python 3.10+, standard library. Maturity: implementation supplied, runtime validation pending.

Run from this directory:
```sh
python exemptions.py synthetic-exemptions.json 2026-12-02T01:00:00Z
python -m unittest -v test_exemptions
```
Expected fixture: exemption_expired, exit 1. Exit 0 indicates modeled controls pass; 2 indicates invalid baseline input.

```mermaid
flowchart LR
 A[Normalized inventory] --> B[Baseline and freshness gate]
 B --> C[Exemption lifecycle checks]
 C --> D[Human CAB review]
```

The input requires a complete effective exemption inventory per subscription, including inherited exemptions, normalized upstream. Completeness and approval are asserted evidence, not independently authenticated. This reference requires an expiry even where Azure permits indefinite exemptions. It does not validate policy assignment scope, ticket authenticity or exemption effectiveness.

BAU: review expired exemptions with policy owner, preserve snapshot and ticket, and assess affected services. For P1/P2, communicate actual business impact separately from governance findings; do not automatically revoke an exemption during an outage. Escalate to security and incident command, record emergency CAB approval, and verify compliance after remediation. Rollback: revert the code commit if needed; no Azure state is changed. Do not bypass the existing freshness gate.

Eight regression cases cover approval, expiry boundary, missing expiry, duplicates, completeness and baseline preservation. Runtime results pending.
