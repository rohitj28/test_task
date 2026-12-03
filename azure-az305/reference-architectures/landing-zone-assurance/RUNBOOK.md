# Synthetic governance drift incident

AI-assisted reference, no live infrastructure. Scenario: demo-b is moved outside the approved management group, loses log export and gains standing Owner access.

1. BAU: reconcile expected subscription IDs against inventory; record snapshot UTC time and evidence owner. Reject stale snapshots before running the gate.
2. Triage: establish whether drift is authorized. Escalate suspected unauthorized privilege or loss of audit visibility to security incident command; classify P1/P2 using local impact policy, not finding count.
3. Assign incident commander, identity lead, platform lead and communications owner. Preserve evidence and change history. Notify suppliers only where their service is implicated.
4. CAB: document intended parent, inherited policy effects, RBAC impact, diagnostic destination, approval and rollback owner. No automatic remediation.
5. Restore under approved change: correct parent and logging, remove unauthorized access after validating emergency access. Rollback only to an explicitly approved safe configuration; never restore unauthorized privileges merely to clear an alert.
6. Verify fresh inventory, inherited controls, actual log arrival and authorized access; rerun the gate. Require independent review before closure.
7. Executive update: affected scope, confirmed impact, containment, next decision and next update time. Record SLA timestamps, evidence links, handover owner and RCA actions.

Failure modes: incomplete inventory, delayed policy evaluation, stale role exports, inherited access and false confidence from normalized booleans. Keep incident open until independently verified.

## Freshness gate operational decision

Use the freshness wrapper with a trusted review timestamp. A stale or future observation blocks CAB readiness and incident closure; request a new export, verify clock synchronization and retain the original evidence. Do not alter timestamps to obtain a pass. Escalate persistent collection failures to the monitoring owner and record next update time. No infrastructure rollback is performed by this offline tool; revert the code change through a normal reviewed commit if required.

## Integrated CAB evidence handover

Record approved topology revision, export owner, UTC collection time, subscription coverage and assignment export limitations. Exit 2 means invalid evidence: suspend readiness, assign platform and identity owners and request corrected independent snapshots. Exit 1 means modeled control failure: retain findings and escalate inherited privilege to security. Exit 0 permits human review only. For the synthetic inherited Owner case, verify the approved role removal and fresh assignment export before closure; record incident SLA timestamps, next executive update and named handover owner. Do not change live resources using this tool.
