# Synthetic case study: false recovery after collector failure

AI-assisted reference work; not a production incident. Maturity: reference implementation, validation pending.

## Situation and architecture
A two-resource service has a healthy VM probe but no database telemetry. An inventory source independent of the collector provides the expected IDs. The inventory gate reconciles the snapshot before incident command considers recovery.

## Decision and runbook
1. Freeze the expected inventory at the incident scope; record owner and timestamp.
2. Run the reconciliation; missing or unexpected IDs block restoration.
3. Investigate collector connectivity, ingestion delay and database service probes separately. Do not infer a database outage from absent telemetry.
4. Notify the incident commander and service owner. Example update: "VM probe healthy; database health unverified. Recovery not confirmed. Next update in 30 minutes."
5. Record supplier ticket, SLA clock and evidence; obtain independent fresh service probes and owner approval before closure.
6. If a collector change caused the gap, use approved emergency CAB to revert it and repeat the checks. The offline tool has no infrastructure side effects.

## Reproduction
Python 3.10+ standard library: run python -m unittest -v in this directory. Run python inventory.py example.json inventory-example.json; exit 2 means recovery gate blocked. Exit 0 is only a candidate, not closure approval. KQL fixture independently illustrates missing telemetry; expected rows: vm-demo healthy, db-demo missing. KQL does not check unexpected IDs or duplicate observations and is not a replacement for the Python gate.

## Limitations
Inventory provenance and freshness must be independently established. No live Azure, credentials or employer data. No production SLA or incident severity inferred.
