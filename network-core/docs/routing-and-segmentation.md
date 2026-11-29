# Routing and segmentation reference patterns

AI-assisted; static review only, device validation pending. Independent synthetic scenarios, not one deployable topology. RFC 5737 addresses and private ASNs.

| Pattern | Design choice | Verification | Rollback |
|---|---|---|---|
| OSPF | Point-to-point area 0, passive by default | show ip ospf neighbor; show ip route ospf | Restore captured interface and OSPF process configuration |
| BGP | Exact inbound/outbound prefix filters, maximum-prefix guard | show bgp ipv4 unicast summary; inspect received/advertised routes | Shut new peer, restore prior filters and peer configuration |
| NX-OS VRF | Dedicated SVI, no route leaking | show vrf; show ip route vrf LAB-APP | Remove new SVI only if unused, restore checkpoint |
| SRX | Host-specific HTTPS permit, session-close logging | commit check; inspect policy order and session logs | Use commit confirmed in lab; rollback 1 and commit if needed |

Before changes: confirm platform/release, interface naming, addressing, existing policy order, management reachability and out-of-band access; capture baseline and approved rollback. Never apply snippets blindly. OSPF authentication and BGP session authentication require site-specific secure secret provisioning and are not included. BGP maximum-prefix may tear down the session; tune for expected route scale. SRX implicit deny assumes no broader matching policy. NX-OS SVI requires an active VLAN member. No credentials or live endpoints.

Offline checker: from python/ run python -m unittest -v test_prefix_policy and python prefix_policy.py --allowed 198.51.100.0/24 --advertised 198.51.100.0/25. Exit 1 indicates unexpected prefixes, 2 invalid input. Exact-match semantics intentionally reject more specifics.
