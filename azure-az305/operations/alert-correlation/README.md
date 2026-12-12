# Azure alert correlation
AI-assisted reference work; synthetic data only. Maturity: implemented, regression execution pending. Python 3.10+, standard library.

```mermaid
flowchart LR
 A[Normalized alert export] --> B[UTC and duplicate checks]
 B --> C[30 minute service grouping]
 C --> D[Human incident review]
```

Run from this directory: `python correlate.py example.json` and `python -m unittest -v`. Input is an as_of UTC timestamp and alert records with id, service, signal and observed_at. Output groups recent alerts by service, lists unique signals and flags availability signals for review. Duplicate identical events are ignored; conflicting IDs and future timestamps fail closed. Older events are excluded, not declared resolved. Empty output is not evidence of health.

This is not causal correlation or an Azure API integration. Service mapping must be independently verified. No automatic P1/P2 assignment, suppression or incident closure. See [runbook](RUNBOOK.md) and [synthetic KQL](correlation.kql). Rollback: revert the reference commit; no infrastructure changes occur.

## Ownership handover
Run `python handover.py handover.json` using synthetic inputs. See [handover runbook](HANDOVER.md). The owner inventory must be a mapping of nonblank service names to nonblank team names; missing or malformed inventory is rejected. Unknown services require human ownership assignment. An empty result never authorizes closure. Maturity: implemented; runtime regression execution pending.

## Supplier assurance
See [supplier runbook](SUPPLIER.md) for deadline and ownership checks, escalation reason codes and freshness-gated briefings. Use `python -m unittest -v test_supplier_review test_supplier_briefing` to validate both modules. Synthetic evidence only; no automatic notifications or closure. Maturity: implemented, runtime validation pending.
