# Inspected hybrid hub-and-spoke: route assurance

AI-assisted engineering reference. Synthetic topology; no Azure deployment. Python 3.13.5 offline unit tests passed (6 cases, 29 November 2026, local execution of equivalent source); Terraform/provider and Azure data-plane validation pending.

## Architecture and risk

A shared connectivity hub centralises inspection between application spokes and on-premises networks. A default UDR alone does not guarantee inspection: more-specific propagated or system routes can win. Symmetric return routing is equally important for stateful firewalls.

```mermaid
flowchart LR
  A[Application spoke 10.1.0.0/16] --> F[Azure Firewall in hub 10.0.0.0/16]
  F --> G[ExpressRoute or VPN gateway]
  G --> O[On-premises 172.16.0.0/16]
  O -. return via gateway subnet routing .-> F
```

## Composition

Reuse the existing [VNet, NSG and route-table modules](../../terraform/modules/README.md). Allocate dedicated AzureFirewallSubnet and GatewaySubnet; validate SKU-specific sizing and gateway restrictions. Establish hub/spoke peering with forwarded traffic and gateway transit only where required. Add explicit approved destination UDRs toward the firewall; evaluate BGP propagation per subnet. Design gateway return routing separately and avoid unsupported default routes on GatewaySubnet. Do not assume this design is deployable without reviewing effective routes, gateway type, firewall SKU and regional constraints.

The existing route-table module supplies only a default route; this project adds a pre-change route-intent review rather than pretending that module alone enforces inspection.

## Offline review interface

Run from this directory with Python 3.10+ (standard library only):

```sh
python -m unittest -v
python route_audit.py example.json
```

Expected example finding: REVIEW: app 172.16.2.0/24 more-specific non-firewall route. Exit 0 means no modeled findings, 1 means findings, 2 means invalid input. Input contains named IPv4 address spaces and per-spoke inspection destinations plus candidate routes; next_hop is a symbolic label, with firewall indicating the intended inspection hop.

This is a conservative intent linter, not an Azure route simulator. It does not model route origin precedence, service endpoints, private endpoint network policies, BGP dynamics, IPv6, return paths or actual next-hop reachability. More-specific routes can be flagged even when overridden by another route. Supply candidate routes from an independently reviewed design; a clean result is not proof of connectivity.

## Operational acceptance and rollback

Before change: export existing route tables and associations, capture effective routes for representative NICs, record firewall health and baseline approved application probes. Review overlapping address spaces, asymmetric paths and gateway propagation.

Stage one noncritical subnet first. Verify Network Watcher next hop and effective routes, firewall logs for both directions, approved application connectivity and denied-flow tests. Stop on unexpected bypass, asymmetric sessions or loss of critical connectivity. Restore previous route-table association and propagation settings from the reviewed change record; recheck effective routes and application probes. Do not automatically fail open to internet or uninspected gateway routes.

## Trade-offs

Central inspection simplifies governance but increases firewall processing cost, latency and shared failure impact. Zone-redundant deployment can mitigate zonal failure where supported; regional failure requires a separate regional design and tested routing recovery. ExpressRoute and VPN backup need explicit route preference and failover testing. Compare firewall processing, peering and gateway costs before rollout.

References: [Azure routing](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-udr-overview), [hub-spoke architecture](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/hub-spoke).
