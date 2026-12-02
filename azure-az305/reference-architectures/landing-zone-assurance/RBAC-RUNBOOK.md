# Inherited RBAC assurance
AI-assisted synthetic reference. Python 3.10+, standard library. Runtime validation pending.

Run from this directory:
```sh
python rbac_assurance.py synthetic-rbac.json
python -m unittest -v test_rbac_assurance
```
Expected: two findings (demo-1 inherited permanent Owner, demo-2 direct eligible User Access Administrator), exit 1; eleven regression cases supplied. Exit 0 means no modeled findings; exit 2 means invalid evidence.

## Architecture and limitations
Normalized scope parent map -> ancestor traversal -> assignment classification -> human governance review.
The model does not resolve group membership, deny assignments, conditions, custom role permissions, PIM expiry or Azure API completeness. Eligible access is a review item, not proof of active privilege. No credentials or live calls.

## Operational decision
For BAU, collect a fresh approved scope and assignment inventory; record evidence timestamp and owner externally. For an unexpected permanent inherited Owner, escalate to identity and subscription owners; assess actual exposure before declaring incident priority. For active compromise follow the incident command process. Do not remove inherited roles automatically: parent-scope changes can affect sibling subscriptions. CAB must review blast radius, approved replacement access, emergency access and restoration checks. Record supplier dependencies, decision owner, next update and evidence links. Re-run the gate after an authorized change; independently verify effective access and workload continuity. Rollback is an approved restoration of the previous access configuration, not a script action.
