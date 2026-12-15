"""AI-assisted synthetic reference. Python 3.11+, offline CLI."""
import argparse
import json
import sys
from supplier_ticket_batch import assess

def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline evidence review")
    parser.add_argument("snapshot")
    args = parser.parse_args(argv)
    try:
        with open(args.snapshot, encoding="utf-8") as stream:
            packet = json.load(stream)
        if not isinstance(packet, list):
            raise ValueError("invalid snapshot type")
        result = assess(packet)
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        print(f"Invalid evidence: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0

if __name__ == "__main__":
    sys.exit(main())
