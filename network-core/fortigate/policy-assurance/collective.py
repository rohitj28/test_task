"""AI-assisted synthetic offline first-match coverage, Python 3.9+."""
from ipaddress import IPv4Network
import json
import sys

def rect(rule):
    s,d = (IPv4Network(rule[k]) for k in ("src","dst"))
    return (int(s.network_address),int(s.broadcast_address),int(d.network_address),int(d.broadcast_address))

def subtract(a,b):
    x,y,z,w=a
    i,j,k,l=max(x,b[0]),min(y,b[1]),max(z,b[2]),min(w,b[3])
    if i>j or k>l:
        return [a],False
    return [r for r in [(x,i-1,z,w),(j+1,y,z,w),(i,j,z,k-1),(i,j,l+1,w)] if r[0]<=r[1] and r[2]<=r[3]],True

def audit(rules, limit=10000):
    prior=[]
    seen=set()
    out=[]
    for r in rules:
        if r["id"] in seen or type(r["enabled"]) is not bool or r["action"] not in ("accept","deny"):
            raise ValueError("invalid or duplicate rule")
        seen.add(r["id"])
        if not r["enabled"]:
            continue
        box=rect(r)
        scope=tuple(r[k] for k in ("ingress","egress","service"))
        remaining=[box]
        contributors=[]
        actions=set()
        for old,area,key in prior:
            if key!=scope:
                continue
            pieces=[]
            hit=False
            for part in remaining:
                fragments,covered=subtract(part,area)
                pieces.extend(fragments)
                hit=hit or covered
                if len(pieces)>limit:
                    raise ValueError("fragment budget exceeded; review manually")
            if hit:
                contributors.append(old["id"])
                actions.add(old["action"])
            remaining=pieces
            if not remaining:
                break
        if contributors:
            kind="partial"
            if not remaining:
                kind="redundant-action" if actions=={r["action"]} else "shadowed-action" if r["action"] not in actions else "mixed-action-shadow"
            out.append(dict(rule=r["id"],kind=kind,contributors=contributors))
        prior.append((r,box,scope))
    return out

if __name__=="__main__":
    with open(sys.argv[1],encoding="utf-8") as f:
        print(json.dumps(audit(json.load(f)),indent=2))
