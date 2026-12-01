"""AI-assisted synthetic reference, Python 3.10+. Offline SLA clock."""
import json
import sys
from datetime import datetime, timezone

def stamp(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('timezone required')
    return t.astimezone(timezone.utc)

def assess(data):
    start, end = map(stamp, (data['start'], data['verified']))
    target = data['target_minutes']
    if type(target) is not int or target <= 0 or end < start:
        raise ValueError('invalid target or timeline')
    spans = sorted((stamp(p['start']), stamp(p['end'])) for p in data.get('approved_pauses', []))
    merged = []
    for a, b in spans:
        if not start <= a < b <= end:
            raise ValueError('pause outside incident or reversed')
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a,b))
    elapsed = (end-start).total_seconds()
    paused = sum((b-a).total_seconds() for a,b in merged)
    charge = elapsed-paused
    return {'elapsed_seconds': elapsed, 'paused_seconds': paused, 'chargeable_seconds': charge, 'target_met': charge <= target*60}

if __name__ == '__main__':
    try:
        with open(sys.argv[1], encoding='utf-8') as f:
            print(json.dumps(assess(json.load(f)), indent=2))
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        sys.exit(2)
