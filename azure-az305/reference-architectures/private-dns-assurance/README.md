# Private DNS resolution assurance

AI-assisted synthetic reference, Python 3.10+, standard library only. Offline model; no deployment or live DNS verification. Tests supplied, execution not yet verified.

```mermaid
flowchart LR
  O[On-prem client] --> F[Conditional forwarder]
  F --> R[Azure DNS Private Resolver inbound]
  S[Spoke client] --> D[Azure DNS]
  R --> Z[Private DNS zone]
  D --> Z
  Z --> E[Private endpoint 10.2.0.4]
```

Collect final A/AAAA answers from each authorised client context; normalise to the JSON fixture. The model assumes a single expected endpoint IP per FQDN; multi-endpoint DNS and CNAME chains require a richer model. It does not infer zone links, connectivity, or actual service reachability.

Run `python -m unittest -v` and `python audit.py example.json` from this directory. Expected fixture output is one unexpected_answer for onprem and exit 1. Exit 0 means observed answers match the declared model, not that Azure is healthy.

## Operations
Before a change, capture zone records, VNet links, conditional forwarders, TTLs and resolver health. During an incident compare spoke and on-prem answers; distinguish missing records, forwarding failures and stale/public answers. Verify TCP/TLS and application health independently. Escalate to DNS and application owners if critical service impact persists; incident priority follows the organisation's impact matrix.

Rollback: restore approved record/link/forwarder configuration from the change snapshot, allow TTL expiry, repeat probes from each context and obtain service-owner confirmation. Avoid enabling public access as a DNS workaround.

Central resolver simplifies hybrid forwarding but adds cost and a shared dependency; distributed resolution increases operational overhead. Private DNS does not itself enforce network access.
