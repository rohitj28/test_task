# Multi-window burn rate

AI-assisted synthetic reference, Python 3.10+, runtime validation pending. Run `python burn_rate.py burn_rate.json` and `python -m unittest -v test_burn_rate` in this directory.

Architecture: confirmed outage intervals → existing overlap-safe budget engine → 5-minute and 60-minute windows → evidence gate → service owner. Both windows must reach 14.4 times the allowed error fraction to recommend paging. This is an illustrative policy, not an Azure default or contractual SLA. Coverage flags must independently attest each entire window; absent evidence blocks the decision. Input is JSON with offset-aware as_of, target percentage, coverage flags and confirmed closed outage intervals. Open outages must be explicitly bounded at the snapshot cutoff upstream. Output contains both budgets, advisory action and a false change authorization flag.

Synthetic case: five-minute private DNS failure at 99.9% target; expected burn ratios 1000 and approximately 83.33. Incident command confirms impact and priority, requests supplier evidence, issues stakeholder updates and verifies restoration before closure. Missing evidence requires monitoring repair and manual triage, not suppression of existing alerts. Rollback: revert the related commits; preserve original incident records. No live APIs or deployment.
