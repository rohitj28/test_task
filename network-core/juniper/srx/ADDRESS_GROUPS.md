# Nested address inventory assurance

AI-assisted synthetic reference; executable prototype, runtime tests pending. Python 3.10+, normalized IPv4 Junos 23.x design target, not device-certified.

Input: mapping of names to nonempty lists of strict IPv4 CIDRs or explicit @name references. Output: mapping of names to canonical collapsed CIDRs. Architecture: inventory -> recursive dependency resolution -> cycle/missing reference rejection -> canonical networks -> ordered policy evaluator. No parsing of native Junos syntax or zone-specific address books.

Example: two adjacent /25 documentation networks collapse into a /24; a circular group blocks evaluation rather than silently omitting members. Run python -m unittest -v test_address_groups. For integration, pass expand(snapshot["objects"]) as the objects mapping to ordered_probes.evaluate; the evaluator remains unchanged in this increment.

BAU/CAB: preserve the original inventory, compare resolved memberships before and after a proposed change, escalate missing or cyclic references to firewall ownership, and stop rollout on invalid evidence. Record affected groups and dependent policies in the change record. Restore the approved snapshot through separate authorized procedures if needed and repeat positive and negative flow checks. No live access or automated remediation. Large or deeply nested inventories are outside the tested scope.
