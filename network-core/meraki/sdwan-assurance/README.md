# Meraki SD-WAN restoration assurance
AI-assisted reference work; synthetic data only. Maturity: implementation and regression cases supplied, execution pending. Python 3.10+, standard library only. No device access or API calls; normalized observations are not a Dashboard API contract.

```mermaid
flowchart LR
 A[WAN observations] --> C[Offline assurance]
 B[DNS application VPN probes] --> C
 C --> D[Restoration gate]
 D --> E[Human incident commander]
```

Run from this directory:
```sh
python assure.py --test
python -m unittest -v test_assure
python assure.py healthy.json
python assure.py degraded.json
```
Expected CLI exit codes: healthy 0, degraded 1. Both links must be up with observations aged 0–120 seconds, active link valid, all three probes explicitly passed with ages 0–120 seconds. Output is JSON with restored and blockers. A working backup link alone does not establish full restoration. Input must be normalized by a trusted collector; observation authenticity and collector clock accuracy are not independently checked. Probe schema now requires objects such as `{"passed": true, "age_seconds": 10}`; legacy boolean probes fail closed. Malformed nested objects and invalid JSON fail closed. Missing files remain CLI errors.

See [operational runbook](RUNBOOK.md). Rollback: no changes are made by this tool; revert a separately approved network change only through its documented change plan.

## Incident SLA reporting
See [SLA clock](SLA.md) for offline elapsed and chargeable time calculation, six locally passed regression cases, and contractual review limitations. The original restoration suite remains execution pending.

## Integrated restoration verification
See [service continuity](SERVICE-STATE.md) and [stability gate](STABILITY.md). Run `python -m unittest -v test_restoration_integration` for five unmocked cases covering the full classifier chain, backup-only service, stale application evidence, missing DNS and human approval. Execution pending; no live validation.
