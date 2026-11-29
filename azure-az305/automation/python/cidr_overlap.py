"""Report overlapping IPv4 or IPv6 networks without modifying infrastructure."""
import ipaddress
import itertools
import sys

def overlaps(values):
    networks = [ipaddress.ip_network(v, strict=True) for v in values]
    return [(str(a), str(b)) for a, b in itertools.combinations(networks, 2)
            if a.version == b.version and a.overlaps(b)]

if __name__ == "__main__":
    for a, b in overlaps(sys.argv[1:]):
        print(f"{a} overlaps {b}")
