# Offline Azure BAU health assurance

AI-assisted reference work; synthetic data only. Maturity: implementation and regression tests supplied, execution pending. Python 3.10+, standard library.

Architecture: normalized monitoring export -> timestamp and identity validation -> health classification -> human incident commander review. No Azure API access. Run `python health.py example.json` and `python -m unittest -v` from this directory.

Input: as_of UTC timestamp and resource records with id, observed_at and state (healthy/degraded/unavailable). Output: per-resource status and age plus restoration candidate flag. Observations older than 15 minutes become unknown; future observations and duplicate IDs fail closed. Empty snapshots cannot establish recovery. The example should return false for restoration.

Runbook: compare expected inventory with monitoring export before running; missing resources are not detected by this evaluator. Check collector freshness, Azure Resource Health, application probes and dependency telemetry independently. Escalate unavailable critical services to incident command; severity requires business impact and SLA context. Record timestamps, supplier ticket, owner and next update. Do not infer root cause from health state. Before closing, obtain fresh independent service probes and service-owner approval. Rollback: revert the monitoring rule or collector change through approved CAB procedure; this script itself makes no changes.

Limitations: no live Azure validation, no alert correlation, no inventory reconciliation, no automatic severity or closure. Do not treat a restoration candidate as approval.

## Inventory-aware extension
Use `python inventory.py example.json inventory-example.json` to reconcile an independently maintained expected inventory. Missing and unexpected IDs block recovery. Exit 2 indicates blocked recovery; invalid input raises an error. See [synthetic case study](CASE-STUDY.md) and [KQL fixture](monitor-freshness.kql). Six additional regression tests supplied; execution pending. The original health.py alone still does not reconcile inventory.

## Supplemental restoration evidence
See [evidence gate](RESTORATION-EVIDENCE.md) for an offline two-source evidence count; experimental, not closure approval.
