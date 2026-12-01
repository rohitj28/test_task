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
Expected CLI exit codes: healthy 0, degraded 1. Both links must be up with observations aged 0–120 seconds, active link valid, all three probes explicitly true. Output is JSON with restored and blockers. A working backup link alone does not establish full restoration. Input must be normalized by a trusted collector; probe freshness and observation authenticity are not independently checked. Malformed nested objects can raise errors; treat these as failed assurance, never as success.

See [operational runbook](RUNBOOK.md). Rollback: no changes are made by this tool; revert a separately approved network change only through its documented change plan.
