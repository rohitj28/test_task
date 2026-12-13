# Shift handover with restoration evidence

AI-assisted synthetic reference. Maturity: implemented, runtime validation pending. Python 3.11+, standard library only.

```mermaid
flowchart LR
 A[Snapshot] --> B[Assurance gate]
 B --> C[Owned action queue]
 C --> D[Incoming commander]
```

Run `python handover.py handover-example.json` from this directory. Output includes the assured executive brief, action owners, supplier reference and next update. The sample should be a restoration candidate, never authorized closure. Change supplier restored to false to exercise an investigating handover. Remove service_probe evidence to exercise missing evidence. Invalid input exits 2. No tickets or messages are sent. Owners are illustrative and must be confirmed by the incoming commander. The original snapshot is the audit record; do not overwrite it. Revert the commit to roll back code. Run `python -m unittest -v test_handover`.
