# Azure Firewall flow evidence triage

AI-assisted reference, synthetic documentation addresses only. Python 3.10+, standard library. Maturity: implementation, runtime validation pending. KQL schema/runtime validation pending.

```mermaid
flowchart TD
 A[Scoped firewall log export] --> B[Normalize flow and UTC timestamp]
 B --> C[Five-minute evidence window]
 C --> D[Allow deny conflict or missing evidence]
 D --> E[Engineer verifies routing DNS and application]
```

Run `python diagnose.py example.json` and `python -m unittest -v` from this directory. Expected sample output: {"finding": "observed_deny"}. Exit 2 means malformed input or unreadable file; exit 0 means analysis completed, not healthy service. Input is a normalized JSON flow and event list; export conversion is manual. Scope to one firewall and one incident before analysis. No cloud credentials or writes.

An allow is not proof of delivery; a deny is not proof of root cause. Missing logs may mean bypass, ingestion delay or diagnostic settings failure. This reference excludes NAT, application rules, source ports, asymmetric return paths and rule precedence reconstruction. Mixed actions require manual chronology review. Rollback: revert the reference commit if necessary; never change a firewall from this output. See RUNBOOK.md.
