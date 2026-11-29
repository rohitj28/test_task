"""Offline IPv4 route-intent checks; no Azure API calls."""
import ipaddress as ip
import json
import sys


def audit(model):
    findings = []
    spaces = [(x['name'], ip.IPv4Network(x['cidr'])) for x in model['spaces']]
    for i, (name, net) in enumerate(spaces):
        for other, candidate in spaces[i+1:]:
            if net.overlaps(candidate):
                findings.append(f'OVERLAP: {name} / {other}')
    for spoke in model['spokes']:
        routes = [(ip.IPv4Network(r['prefix']), r['next_hop']) for r in spoke['routes']]
        for target in spoke['inspect']:
            dest = ip.IPv4Network(target)
            covering = [(n,h) for n,h in routes if dest.subnet_of(n)]
            if not covering:
                findings.append(f'MISSING: {spoke["name"]} {dest}')
            else:
                longest = max(n.prefixlen for n,h in covering)
                if any(h != 'firewall' for n,h in covering if n.prefixlen == longest):
                    findings.append(f'BYPASS: {spoke["name"]} {dest}')
            for n,h in routes:
                if n != dest and n.subnet_of(dest) and h != 'firewall':
                    findings.append(f'REVIEW: {spoke["name"]} {n} more-specific non-firewall route')
    return findings


if __name__ == '__main__':
    try:
        with open(sys.argv[1], encoding='utf-8') as f:
            findings = audit(json.load(f))
    except (IndexError, KeyError, ValueError, TypeError, OSError) as exc:
        print(f'Invalid input: {exc}', file=sys.stderr)
        sys.exit(2)
    print('\n'.join(findings) if findings else 'No route-intent findings')
    sys.exit(bool(findings))
