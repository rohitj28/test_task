"""Offline exact-prefix allowlist checker. Python 3.10+, no dependencies."""
import ipaddress
import argparse

def unexpected(advertised, allowed):
    approved = {ipaddress.ip_network(p, strict=True) for p in allowed}
    return sorted({str(n) for p in advertised
                   if (n := ipaddress.ip_network(p, strict=True)) not in approved})

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allowed", nargs="+", required=True)
    parser.add_argument("--advertised", nargs="+", required=True)
    args = parser.parse_args()
    try:
        violations = unexpected(args.advertised, args.allowed)
    except ValueError as exc:
        parser.error(str(exc))
    for prefix in violations:
        print(prefix)
    return int(bool(violations))

if __name__ == "__main__":
    raise SystemExit(main())
