"""AI-assisted offline IPv4 address resolution; synthetic reference, Python 3.9+."""
from ipaddress import IPv4Network, collapse_addresses
from collective import subtract
import json
import sys

def resolve(names, objects, groups, limit=4096):
    if set(objects) & set(groups):
        raise ValueError("ambiguous object/group name")
    if not isinstance(names, list) or not names:
        raise ValueError("expected nonempty address list")
    result = []
    visits = 0
    def walk(name, stack):
        nonlocal visits
        visits += 1
        if visits > limit or len(stack) >= 64:
            raise ValueError("resolution budget exceeded")
        if name in stack:
            raise ValueError("cyclic group: " + name)
        if name in objects:
            result.append(IPv4Network(objects[name]))
        elif name in groups:
            members = groups[name]
            if not isinstance(members, list) or not members:
                raise ValueError("invalid group: " + name)
            for member in members:
                walk(member, stack + (name,))
        else:
            raise ValueError("unknown or unsupported object: " + name)
    for name in names:
        walk(name, ())
    return list(collapse_addresses(result))

def audit_objects(data, limit=10000):
    prior, out, seen = [], [], set()
    for rule in data["rules"]:
        ident = rule["id"]
        if ident in seen or type(rule["enabled"]) is not bool or rule["action"] not in ("accept", "deny"):
            raise ValueError("invalid or duplicate rule")
        seen.add(ident)
        if not rule["enabled"]:
            continue
        src, dst = (resolve(rule[k], data["objects"], data["groups"]) for k in ("src", "dst"))
        if len(src)*len(dst) > limit:
            raise ValueError("rectangle budget exceeded")
        boxes = [(int(s.network_address), int(s.broadcast_address), int(d.network_address), int(d.broadcast_address)) for s in src for d in dst]
        remaining = boxes[:]
        scope = tuple(rule[k] for k in ("ingress", "egress", "service"))
        contributors, actions = [], set()
        for old, areas, key in prior:
            if key != scope:
                continue
            hit = False
            for area in areas:
                pieces = []
                for part in remaining:
                    fragments, covered = subtract(part, area)
                    pieces.extend(fragments)
                    hit |= covered
                    if len(pieces) > limit:
                        raise ValueError("fragment budget exceeded")
                remaining = pieces
            if hit:
                contributors.append(old["id"])
                actions.add(old["action"])
            if not remaining:
                break
        if contributors:
            kind = "partial" if remaining else "redundant-action" if actions == {rule["action"]} else "shadowed-action" if rule["action"] not in actions else "mixed-action-shadow"
            out.append(dict(rule=ident, kind=kind, contributors=contributors))
        prior.append((rule, boxes, scope))
    return out

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(audit_objects(json.load(f)), indent=2))
