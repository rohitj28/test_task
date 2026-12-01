# Service availability evidence assurance
AI-assisted reference work; synthetic data only. Maturity: implemented, regression execution pending.

Python 3.10+ standard library. Run `python sla.py example.json` and `python -m unittest -v` from this directory. Input is one service's UTC-offset reporting window, target percentage, confirmed outage intervals and explicit evidence completeness. Output is observed downtime seconds, availability percentage and met/breached/unknown status. Example expected: 600 seconds, approximately 83.333%, breached.

```mermaid
flowchart LR
 A[Confirmed outage evidence] --> C[Clip and merge intervals]
 B[Reporting window] --> C
 C --> D[Calculate observed availability]
 D --> E[Evidence completeness gate]
 E --> F[Service owner review]
```

Overlapping incidents must not double-count downtime. Missing evidence produces unknown, not compliance. This is a time-based internal SLO reference, not an Azure contractual SLA calculator; exclusions, request-based SLOs, partial outages and open incidents require separate adjudication. No live APIs or deployment. Rollback: revert the relevant commit and retain original evidence. See [runbook](RUNBOOK.md).
