# Error budget operational reference
AI-assisted synthetic reference; Python 3.10+, standard library. Maturity: implemented, runtime validation pending.

The error budget adapter reuses the existing interval-union calculator. Input is the same service reporting window, target and outage evidence. Output includes allowed, consumed and remaining seconds, consumption ratio and evidence-gated status. The ratio is total window consumption, not a rolling alert burn rate.

For a synthetic one-hour window at 99%, the allowance is 36 seconds. A confirmed 60-second outage leaves -24 seconds. A 100% target has no defined consumption ratio. Incomplete evidence means all numeric outputs are provisional.

Run from this directory: `python -m unittest -v test_error_budget`.

BAU: review budget and evidence completeness before reporting. For P1/P2, escalate negative remaining budget to the service owner, record customer impact and supplier ticket, and assess change restrictions through CAB. Do not automatically block emergency restoration changes. Verify recovery independently and preserve incident timestamps for RCA. Rollback: revert the adapter, tests and documentation commits; retain source evidence. No live access or deployments.
