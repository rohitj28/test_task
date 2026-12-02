# CAB evidence review — integrated landing zone assurance

AI-assisted reference work. Synthetic data only. Python 3.10+, standard library. Runtime validation pending.

Run from this directory:
```sh
python -m unittest -v
python cab_readiness.py synthetic-cab-ready.json 2026-12-01T12:00:00Z
python cab_readiness.py synthetic-cab-blocked.json 2026-12-01T12:00:00Z
```
Expected exit codes: 0 for ready, 1 for stale evidence, 2 for invalid input. Ready means eligible for human review, never approval.

```mermaid
flowchart LR
 A[Governance snapshot] --> C[Freshness gate]
 B[Inherited RBAC inventory] --> D[Scope and privilege checks]
 C --> E[Combined findings]
 D --> E
 E --> F[Human CAB decision]
```

## Operational workflow
Before CAB, the change owner records scope, evidence timestamps, planned impact, validation criteria and rollback owner. Security reviews inherited privileges and exceptions. Operations verifies policy compliance and logging. If evidence is stale, refresh the complete snapshot; do not edit timestamps to force a pass. Missing scope coverage or cyclic hierarchy requires inventory reconciliation. An emergency change still needs the applicable emergency approval and retrospective review.

## Synthetic case study
A subscription migration is ready for review when governance and RBAC snapshots are current and no modeled findings remain. In the blocked fixture, RBAC evidence is twenty minutes old against the illustrative fifteen-minute threshold. The change owner defers approval, requests refreshed evidence from identity operations and reruns the gate. Record the findings and decision in the change record. The threshold is not a contractual SLA.

## Rollback and limitations
This tool makes no Azure changes. Revert an erroneous reference-code change with a normal Git revert; do not rewrite history. For an actual change, use a separately approved workload-specific rollback plan and verify service health, connectivity and monitoring before closure. The tool trusts normalized evidence and does not prove Azure API completeness, PIM configuration or continuous service health.
