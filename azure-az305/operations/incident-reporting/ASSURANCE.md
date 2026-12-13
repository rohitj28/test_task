# Timestamped restoration assurance

AI-assisted synthetic reference; maturity: implemented, runtime validation pending. Python 3.11+, standard library only.

The existing executive view is wrapped by assurance.assured_brief(data, max_age_minutes=30). Supply the original incident snapshot plus evidence_records keyed by telemetry, service_probe, owner_approval and supplier (when applicable). Each record requires a nonblank reference and timezone-aware observed_at. References are assertions, not authenticated telemetry. The 30-minute limit is illustrative, inclusive at the boundary, not a contractual SLA.

```mermaid
flowchart LR
 A[Incident snapshot] --> B[Executive report]
 B --> C[Timestamp and reference gate]
 C --> D[Commander review]
```

Run from this directory: python -m unittest -v test_assurance. Missing, stale, future or failed evidence keeps the incident investigating. Supplier acknowledgement is not resolution. The output never authorizes closure. For a private DNS outage, obtain fresh DNS and application probe records, confirm service owner approval, and request a refreshed supplier export if applicable. Retain the original snapshot for audit. Rollback by reverting the assurance commits; do not alter incident evidence.
