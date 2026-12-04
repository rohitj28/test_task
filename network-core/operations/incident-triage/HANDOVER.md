# Major incident handover assurance

AI-assisted synthetic reference; Python 3.10+, standard library. Runtime validation pending. No live integrations.

```mermaid
flowchart LR
 A[Incident evidence] --> B[Ownership and chronology checks]
 B --> C[Next update and open action gate]
 C --> D[Human handover confirmation]
```

Synthetic P1 dual-WAN outage: shift A hands over to shift B at 09:59 UTC, assessment at 10:00, next update due 10:15. Run `python handover.py handover-example.json` from this directory (expected exit 0 and candidate true). Run `python -m unittest test_handover` for six regression cases. Exit 2 indicates blocked or invalid evidence.

Duty manager confirms incoming owner on the bridge, reviews impact, supplier tickets, outstanding actions and next update deadline. A candidate is not proof of identity or acceptance; the timestamp is an unauthenticated assertion. The engine does not transfer ownership, send notifications or validate individual action records. If evidence is wrong, retain the original and reassess a corrected copy; outgoing owner remains accountable until human confirmation. No device changes occur.
