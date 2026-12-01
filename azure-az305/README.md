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

- [Landing zone governance evidence gate](reference-architectures/landing-zone-assurance/): subscription placement, policy, audit export and standing privilege checks; seven regression cases supplied, execution pending.
