# Incident SLA clock
AI-assisted reference; synthetic data only. Python 3.10+, standard library. Six local unit cases passed; no live validation.

Run python sla.py sla-example.json and python -m unittest -v test_sla. The example measures 3300 elapsed and chargeable seconds against 2700 target seconds, so target_met is false. Exit 0 means calculation succeeded, not SLA compliance; invalid input exits 2.

Architecture: approved incident timeline -> UTC normalization -> union of approved pause intervals -> elapsed and chargeable seconds -> human contractual review.

Record service recovery separately from full resilience verification. Choose the contractual clock endpoint explicitly; this example uses full verification. Never assume supplier waiting time is an approved exclusion. Incident commander must validate timestamps, evidence, pause authorization and target. Overlapping pauses are counted once; reversed or out-of-window pauses are rejected. This is a closed-incident calculator, not a live countdown or contractual policy engine.

For a breach, notify service owner, retain supplier evidence, record CAB decisions and assign RCA actions. No device changes; rollback consists of correcting the input evidence and rerunning, preserving the original report for audit.
