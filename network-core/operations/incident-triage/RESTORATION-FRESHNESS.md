# Timestamped restoration assurance

AI-assisted synthetic reference; Python 3.10+, standard library only. Regression cases supplied; execution pending. No device access.

```mermaid
flowchart LR
 A[Application probes] --> E[Evidence record]
 B[Routing and redundancy] --> E
 C[Service owner attestation] --> E
 E --> G[Freshness gate]
 G --> H[Human closure review]
```

Run from this directory: `python -m unittest -v test_restoration_freshness` and `python restoration_freshness.py restoration_example.json`.

Input: timezone-aware as_of and restored_at timestamps; four evidence entries with Boolean passed, observed_at and nonblank reference. Output: JSON gate status, blockers and mandatory human approval. The 30-minute observation and 15-minute freshness thresholds are illustrative, not contractual. A passing snapshot does not prove uninterrupted service or authenticate evidence references.

## Synthetic P1 case
A dual-WAN site regains routing at 11:30 UTC. At 12:00 the incident commander checks application, routing, redundancy and owner evidence collected at 11:45. The gate passes at the inclusive boundary. A routing observation one second older blocks closure. Request a fresh probe, retain the original evidence and update stakeholders with the outstanding risk. Do not reset the incident SLA clock on a failed check.

## Failure and rollback
Missing, failed, future or stale evidence blocks closure. Malformed top-level records may raise an exception; treat this as a failed gate, not a pass. If the tool is unavailable, retain incident ownership and use documented manual evidence review. No network configuration is changed; rollback consists of reverting the tool commit through normal review. Never automatically close an incident based on this output.
