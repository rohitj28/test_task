# Azure Architecture & Infrastructure Engineering

A public technical reference collection for cloud architects and infrastructure engineers, covering enterprise Azure architecture, reusable infrastructure as code, security and operational automation. Maintained with AI assistance; examples are not claims of production deployment.

## Flagship engineering references
- [Inspected hybrid hub-and-spoke route assurance](reference-architectures/inspected-hub-spoke/): architecture, route bypass analysis, offline Python tests and change rollback. Six offline tests passed; Azure validation pending.

- [Private DNS resolution assurance](reference-architectures/private-dns-assurance/): synthetic hybrid DNS probes, failure classification and rollback; regression tests supplied, execution pending.

## Reference implementations
- [Reusable Azure modules](terraform/modules/README.md): virtual networks, subnet security, inspection routing, Log Analytics and managed identity.
- [Private compute](terraform/compute/README.md): Linux virtual machine reference and compute design considerations.
- [Operational automation](automation/): PowerShell, Bash and Python infrastructure utilities.

## Engineering standards
Terraform >= 1.7 and AzureRM 4.x for new modules. Prefer private connectivity, explicit egress, least privilege, encrypted remote state and documented design tradeoffs. Provider versions should be locked in consuming roots. Review regional availability, costs, effective routes and access before deployment.

## Validation and safe use
Current examples are reference code; provider-schema validation and deployment testing have not been performed. Use a dedicated authorised sandbox, review plans, and never commit credentials or state. No resources are deployed by this repository alone.

## Roadmap
Windows compute, hub-and-spoke composition, landing zones, policy, private endpoints, resilience and CI validation.

## Operational assurance
- [BAU health and inventory reconciliation](operations/health-assurance/): offline Python recovery gate, synthetic KQL freshness query, regression tests and incident case study. Execution pending.

- [Alert correlation and incident command](operations/alert-correlation/): offline service grouping, synthetic KQL and operational case study; regression execution pending.

- [Service availability evidence assurance](operations/sla-assurance/): overlap-safe outage accounting, evidence completeness gate and incident runbook; regression execution pending.

- [Incident communications evidence gate](operations/incident-reporting/): executive update deadlines, restoration evidence and synthetic DNS incident runbook; runtime validation pending.

- [Azure Firewall flow evidence triage](operations/firewall-diagnostics/): scoped network-rule diagnostics, offline Python classifier, KQL and incident runbook; runtime validation pending.

- [Landing zone governance evidence gate](reference-architectures/landing-zone-assurance/): subscription placement, policy, audit export and standing privilege checks; historical offline CI baseline passed (see evidence below).
- [Inherited RBAC assurance](reference-architectures/landing-zone-assurance/rbac_assurance.py): scope hierarchy and privileged assignment review.
- [Integrated CAB readiness](reference-architectures/landing-zone-assurance/cab_readiness.py): combines governance and RBAC evidence, rejects incomplete coverage and stale observations; human approval remains mandatory.
- [CAB operational runbook](reference-architectures/landing-zone-assurance/CAB-RUNBOOK.md) and [integration regression suite](reference-architectures/landing-zone-assurance/test_cab_readiness.py): historical integrated regression coverage; see commit-specific evidence below. All examples are AI-assisted synthetic references.

### Historical CI evidence
The landing-zone assurance suite recorded 67 passing tests in each of Python 3.10 and 3.12 in [CI run 47404510803](https://github.com/rohitj28/test_task/actions/runs/47404510803). This is historical offline evidence, not certification of the current revision or live Azure deployment. Re-run the suite against the exact candidate commit before CAB review.

- [Multi-window SLO burn-rate monitoring](operations/sla-assurance/burn_rate.py): five- and sixty-minute evidence gates, [synthetic KQL](operations/sla-assurance/burn_rate.kql) and boundary regressions; runtime validation pending.

- [Restoration evidence assurance](operations/sla-assurance/RESTORATION.md): per-path post-mitigation probes, evidence input validation and manual incident closure review; runtime validation pending.

- [Alert ownership and operational handover](operations/alert-correlation/HANDOVER.md): ownership validation, escalation recommendations and manual closure safeguards; runtime validation pending.

- [Supplier update deadline assurance](operations/alert-correlation/SUPPLIER.md): synthetic carrier ticket deadlines, ownership flags and escalation regressions; runtime validation pending.

- [Restoration and availability reconciliation](operations/sla-assurance/RESTORATION-SNAPSHOT.md): incident-bound evidence and provisional availability; regression execution pending.

- [Azure change-window evidence gate](operations/change-assurance/README.md): independent review, freshness and rollback evidence; eight regression cases supplied, execution pending.
