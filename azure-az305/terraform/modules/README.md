# Reusable Azure infrastructure modules

AI-assisted reference implementations. Terraform >= 1.7 and AzureRM 4.x assumed; exact provider version should be locked by the consuming root. No deployment or provider-schema validation performed.

| Module | Interface | Design considerations |
|---|---|---|
| vnet | name, location, resource_group_name, address_space, subnets | Explicit egress required; check CIDR overlap and regional support. |
| nsg | name, location, resource_group_name, subnet_id | Denies inbound including default VNet allow; add explicit approved rules before workload use. Outbound rules remain Azure defaults. |
| route-table | name, location, resource_group_name, subnet_id, firewall_private_ip | Default route only; more-specific routes can bypass inspection. Verify effective routes and return path. |
| log-analytics | name, location, resource_group_name | 30-day retention; configure diagnostic sources separately; ingestion charges apply. |
| identity | name, location, resource_group_name | No role grants by default; grant least privilege separately. |

Root callers must configure AzureRM provider features and subscription ID, authenticate securely, and manage encrypted remote state. Each subnet may have only one NSG and one route-table association; import or reconcile existing associations before adoption. Review plan and rollback impact; do not apply these examples blindly. For validation, run terraform fmt -check, init -backend=false, validate and review plan in an authorised sandbox. No automatic apply.
