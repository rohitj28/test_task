# Service availability evidence assurance
AI-assisted reference work; synthetic data only. Maturity: implemented, regression execution pending.

Python 3.10+ standard library. Run `python sla.py example.json` and `python -m unittest -v` from this directory. Input is one service's UTC-offset reporting window, target percentage, confirmed outage intervals and explicit evidence completeness. Output is observed downtime seconds, availability percentage and met/breached/unknown status. Example expected: 600 seconds, approximately 83.333%, breached.

```mermaid
flowchart LR
 A[Confirmed outage evidence] --> C[Clip and merge intervals]
 B[Reporting window] --> C
 C --> D[Calculate observed availability]
 D --> E[Evidence completeness gate]
 E --> F[Service owner review]
```

Overlapping incidents must not double-count downtime. Missing evidence produces unknown, not compliance. This is a time-based internal SLO reference, not an Azure contractual SLA calculator; exclusions, request-based SLOs, partial outages and open incidents require separate adjudication. No live APIs or deployment. Rollback: revert the relevant commit and retain original evidence. See [runbook](RUNBOOK.md).

## Open incident snapshots
Run `python open_incidents.py snapshot.json` and `python -m unittest -v`. The synthetic fixture reports 600 seconds downtime over 1800 observed seconds, 66.6667% observed availability, unknown status. The explicit as-of cutoff prevents counting future downtime. Unconfirmed impact and unverified restoration force review; a complete reporting window can include a still-open confirmed outage. Partial outages remain outside scope. Maturity: implemented; runtime validation pending. Revert the snapshot-related commits to roll back without modifying original evidence.

## Partial service impact: fixed cohorts
Run `python cohort_availability.py cohorts.json` and `python -m unittest -v` (Python 3.10+). AI-assisted synthetic reference; runtime validation pending. Fixed, mutually exclusive and exhaustive customer cohorts feed the existing interval union calculator, then population-weighted availability and an evidence gate. Expected fixture: 75% weighted availability, breached. This is a user-time proxy, not contractual SLA or request success rate. Do not use changing populations or overlapping cohorts; unknown evidence blocks final compliance. Roll back by reverting the cohort commits. See runbook for incident handling.

### Input validation and evidence regression
Targets must be numeric percentages (not Boolean, string, NaN or infinity). Regression cases cover nested overlapping outages and missing service-level evidence even when every cohort reports complete evidence. Run `python -m unittest -v test_cohort_availability` from this directory. Runtime validation pending; revert the validation and regression commits together if rollback is required.

## Error budget decision report
AI-assisted synthetic reference; Python 3.10+, runtime validation pending. Run `python budget_report.py budget_report.json` and `python -m unittest -v test_budget_report`. The fixture models a 60-second Private DNS outage in a one-hour window with a 99% SLO: 36 seconds allowed, -24 seconds remaining, escalation recommended. The report never authorizes a change. Missing evidence produces provisional reporting and evidence review rather than a compliance decision.

Architecture: JSON evidence → interval union → error budget → decision report → service owner/CAB review. For P1/P2, incident command retains ownership; suppliers confirm restoration evidence, and the service owner validates the reporting window before executive publication. Do not infer incident priority from budget alone. Rollback: revert the report, fixture and regression commits; retain original evidence. No live APIs or deployments.

## Multi-window burn-rate monitoring
AI-assisted synthetic reference; Python 3.10+, KQL execution pending. Run `python burn_rate.py burn_rate.json` and `python -m unittest -v test_burn_rate test_burn_boundaries`. Five and sixty minute windows share the 14.4x illustrative threshold; both must breach to page the service owner. Missing evidence requires review. The KQL fixture models exactly one authoritative aligned sample per minute, with five failed minutes; expected action: page_service_owner. It is a sampled proxy, not exact interval accounting; do not use unaligned or multi-source samples without normalization. Incident command confirms impact and priority, supplier restoration evidence and stakeholder updates; CAB approval remains manual. Rollback by reverting the relevant commits; retain evidence. No live APIs or deployments.

## Restoration evidence assurance
See [restoration runbook](RESTORATION.md), [offline gate](restoration_gate.py) and [regressions](test_restoration_gate.py). Each required path needs fresh post-mitigation evidence from two distinct inventoried failure domains; malformed evidence is rejected. Manual closure only. Runtime validation pending.

### Monitoring independence (AI-assisted synthetic reference)
Supply `source_failure_domains` as a JSON object mapping each probe source to its reviewed failure-domain identifier, e.g. `{"client-a":"zone-a","client-b":"zone-b"}`. Unknown sources hold review; malformed domain labels are rejected. Two aliases in one domain cannot satisfy the gate. Incident command must verify shared DNS, collectors, power and network dependencies before assigning domains; labels alone do not prove independence. Missing inventory intentionally fails closed. Roll back by reverting the related engine, fixture and test changes together. Runtime validation pending.

## Sustained restoration evidence
AI-assisted synthetic reference; runtime validation pending. Require two inventoried failure domains in every one-minute bucket of the five minutes preceding the explicit cutoff, with mitigation no later than the window start. The final bucket includes the cutoff. Any failed probe in the existing ten-minute post-mitigation lookback still holds review. Missing buckets or a short observation period hold review. Bucket coverage is a sampled proxy, not proof of uninterrupted service; tune cadence and observation duration through service-owner review before real use. Run `python restoration_gate.py restoration.json` and `python -m unittest -v test_restoration_gate`. Expected fixture: eligible for manual review, closure_authorized false. Roll back the engine, fixture, tests and documentation together by reverting the commit(s).

### Configurable observation policy
Run `python restoration_gate.py restoration.json --observation-minutes 4 --sampling-minutes 2` for a synthetic two-bucket example. Expected: eligible for manual review, never automatic closure. Defaults remain five and one minutes. Positive integer intervals must divide the observation duration exactly, capped at 1440 minutes. Failed post-mitigation probes are checked over the greater of ten minutes or the observation duration. Invalid policy exits with CLI status 2; a valid hold decision is JSON, not a process failure. Runtime validation pending. Revert the CLI, regression and documentation changes together if needed.


### Malformed evidence and boundary regressions
AI-assisted synthetic reference; Python 3.10+, runtime validation pending. Run `python -m unittest -v test_restoration_gate`. Individual probe records must be objects containing path, source, ok and at; timestamps must be strings with a timezone. The regression suite also checks the inclusive final cutoff and missing service-owner confirmation. A malformed supplier export is rejected rather than treated as healthy; preserve the original export, request a corrected copy, and rerun against the same cutoff before incident command reviews closure. A valid hold is distinct from invalid input (CLI exit 2). Rollback: revert the validation and associated test/documentation commits; never alter original evidence.

### Shared timestamp validation
AI-assisted synthetic reference. Reporting cutoffs, mitigation times and outage timestamps must be strings accepted by Python's ISO parser with an explicit timezone. Non-string values now raise ValueError consistently; equivalent UTC offsets represent the same instant. Run `python -m unittest -v test_restoration_gate` to exercise invalid reporting timestamps and offset equivalence. Runtime validation pending. For malformed supplier timestamps preserve the source export, request correction and repeat assessment with the original reporting cutoff. Roll back the shared parser and associated regression changes together.

### Evidence envelope and inventory validation
AI-assisted synthetic reference, Python 3.10+. The input must be an object containing as_of, mitigation_at, required_paths and probes. Inventory source keys and domain labels must be nonempty trimmed strings. Invalid envelopes and inventory identifiers raise ValueError rather than returning a restoration decision. Preserve malformed supplier exports, request correction, and repeat at the original cutoff; never authorize closure from invalid evidence. Run `python -m unittest -v test_restoration_gate`. Runtime validation pending. Revert the engine, tests and documentation commits together to roll back.

### Multi-path evidence indexing
AI-assisted synthetic reference; Python 3.10+. Probes are grouped by validated path in one pass, avoiding repeated full-inventory scans for each required path. Bucket coverage and failure lookback policies are unchanged; bucket evaluation now indexes each path's recent evidence into half-open time buckets in one pass. Regression cases isolate a hybrid VPN failure from healthy private DNS and reject malformed path values. Run `python -m unittest -v test_restoration_gate`. Runtime and performance validation pending. Revert the indexing and regression commits together if needed; retain original incident evidence.

### Exact observation boundaries
AI-assisted synthetic reference; Python 3.10+. Integer timedelta division assigns a probe at an internal boundary to the next bucket; the exact reporting cutoff belongs to the last bucket. Evidence even one microsecond before the window cannot fill its first bucket. Input order does not change the decision. Run `python -m unittest -v test_restoration_gate` for boundary regressions. Bucket processing is O(N+B) per path for N recent samples and B buckets; this is an algorithmic estimate, not a benchmark. Runtime validation pending. Revert the bucket-index and boundary-test changes together if needed. Preserve evidence and keep manual incident closure controls in place.

### Incident command evidence handover
AI-assisted synthetic reference; runtime validation pending. Three fail-closed regression scenarios cover an unregistered probe source despite complete coverage, mitigation after the reporting cutoff, and truthy non-Boolean confirmation flags. For a P1/P2 handover, record the fixed cutoff, mitigation timestamp, reviewed source inventory, gate decision and outstanding reasons in the incident log. Assign an owner to reconcile unregistered sources with the supplier; do not silently discard them. Correct invalid timestamps against the original evidence before rerunning. Obtain explicit monitoring and service-owner confirmations; strings or numeric flags do not qualify. A hold requires continued incident ownership; eligibility is not closure authorization. Run `python -m unittest -v test_restoration_gate` from this directory. Rollback: revert the associated regression and documentation changes, retaining the evidence and manual closure policy.
