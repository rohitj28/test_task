# Landing zone governance evidence gate

AI-assisted reference work; synthetic data only. Maturity: offline reference; historical CI baseline recorded below, current revision requires its own validation. Python 3.10+, standard library. No Azure credentials or deployment.

```mermaid
flowchart LR
 A[Approved subscription inventory] --> C[Offline assurance]
 B[Normalized governance evidence] --> C
 C --> D[Findings and readiness]
 D --> E[Human CAB decision]
```

Run `python assure.py synthetic.json` and `python -m unittest -v` from this directory. Expected fixture result: four findings for demo-b, exit 1. Exit 0 means all modeled controls pass; exit 2 means malformed input or duplicate inventory. Ten baseline regression cases supplied.

The input is a normalized snapshot, not raw Azure API output. Management group is the required immediate parent for this simplified model. Policy compliance and activity log export are precomputed evidence, not verified by this script. Standing Owner means an unapproved permanent Owner assignment; approved emergency exceptions must be reviewed separately. Missing fields fail closed. This does not model inherited assignments, PIM eligibility, policy exemptions or diagnostic destination health. Do not use as a sole production release gate.

See [runbook](RUNBOOK.md) for evidence collection, escalation and rollback.

## Evidence freshness extension

Run `python freshness.py synthetic-freshness.json 2026-12-01T12:00:00Z`. Expected: five findings, exit 1. The wrapper preserves baseline findings and rejects missing, malformed, future or older-than-900-second subscription timestamps. Eight additional regression cases supplied; current-revision validation required. The timestamp represents the normalized snapshot, not individual Azure control evaluation times. Use a trusted UTC clock for real evidence review. The baseline command remains available for learning only.

## Independent RBAC hierarchy gate

[Implementation](hierarchy_gate.py) | [Regression cases](test_hierarchy_gate.py) | [Synthetic evidence](synthetic-hierarchy.json)

Maturity: implementation supplied; current-revision validation required. Run `python hierarchy_gate.py synthetic-hierarchy.json` (expected exit 1, inherited eligible Owner finding) and `python -m unittest -v test_hierarchy_gate` (five cases). Exit 2 blocks review for invalid or mismatched hierarchy. Exit 0 is not CAB approval.

Approved topology must come from an independently controlled architecture inventory, not the same export as observed evidence. Both maps must cover the same normalized scope universe. This strict equality model intentionally blocks unexpected scopes, missing parents and reparenting. It does not prove assignment export completeness.

For a mismatch, retain both snapshots, escalate to the identity/platform owner, suspend the change and reconcile the inventory through CAB. For emergency changes, record the incident commander, risk acceptance and next review time; never silently bypass the gate. Re-run against fresh evidence before restoration sign-off. Rollback is a reviewed revert of the code change, not a modification to Azure. The integrated cab_readiness.py gate now enforces this check.

## Integrated CAB gate

Run `python cab_readiness.py synthetic-cab.json 2026-12-01T12:00:00Z`. Expected exit 1: inherited permanent Owner. Run `python -m unittest -v test_cab_readiness` for eleven test methods. Current-revision validation required. The mandatory top-level `approved_parents` map must come from independent architecture evidence; legacy inputs without it now exit 2. Exit 0 still requires human approval. See [synthetic CAB input](synthetic-cab.json).

## CLI failure contract

Run `python -m unittest -v test_cab_cli` for seven offline process-level cases (current-revision validation required). Exactly two arguments are required. Missing or extra arguments, unreadable files and malformed JSON return exit 2, with diagnostics on stderr and no JSON on stdout. Automation must inspect the exit status before parsing output. For exit 2, suspend CAB readiness, retain the diagnostic and request corrected evidence from the platform owner; do not treat missing output as a pass. Re-run after correction. Rollback: reviewed revert of the CLI change; no Azure resources are modified.

## Offline regression quality gate

Run `python run_offline_checks.py > assurance-report.json` from this directory using Python 3.10+. The runner discovers local test_*.py modules, writes diagnostics to stderr and emits JSON counts to stdout. Exit 0 requires a nonempty suite with no failures, errors, skips, expected failures or unexpected successes. Exit 1 blocks readiness. Human CAB approval remains mandatory. See [runner](run_offline_checks.py) and [runner regression tests](test_offline_checks.py). Current-revision validation required.

For CI, retain the JSON report and process exit status together with the tested commit SHA. Missing or malformed reports, interrupted jobs and nonzero exit codes must block promotion. Never substitute a prior successful report for the current revision. Synthetic case: a skipped hierarchy test blocks the gate even if every executed test passes; the platform owner must restore coverage and rerun before CAB. Rollback: reviewed revert of the runner change; no Azure deployment or resource changes occur.

## CI evidence and operational handover

Historical baseline: [GitHub Actions run 47404510803](https://github.com/rohitj28/test_task/actions/runs/47404510803), associated with workflow introduction commit `d69d6b1d9540ee4a846529ca1dbbd83c8da6d3cd`. Earlier portfolio reporting recorded 67 tests per Python environment (3.10 and 3.12); these counts were not independently rechecked during this documentation update. Consult the original job logs before relying on them.

For each CAB review, record the exact tested SHA, both matrix job conclusions, report artifact identifiers, evidence collection time, incident/change reference and named human approver. Missing evidence or a SHA mismatch means HOLD, not PASS. During a P1/P2, the incident commander owns escalation and stakeholder updates; the platform owner owns evidence correction. Restoration requires fresh evidence, service-owner verification and an explicit handover. Never infer Azure production readiness from offline regression results.
