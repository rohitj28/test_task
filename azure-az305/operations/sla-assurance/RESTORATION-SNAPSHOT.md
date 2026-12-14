# Incident restoration and availability reconciliation
AI-assisted synthetic reference; Python 3.10+, standard library. Maturity: implemented, regression execution pending.

Architecture: incident snapshot + path evidence → incident ID and cutoff binding → restoration gate → baseline and optional unapproved candidate → human incident command.

Run `python -m unittest -v test_restoration_snapshot` in this directory. The synthetic DNS fixture models impact starting 00:30, mitigation at 00:50 and independent probes from 00:55 to 01:00. The candidate uses the cutoff as a conservative hypothetical outage end; it remains provisional and never authorizes closure. A hold produces no candidate. Invalid identifiers, duplicate incident records and inconsistent chronology are input errors.

P1/P2 handover: retain original exports, record incident ID and cutoff, reconcile supplier ticket and impact with the service owner, communicate the baseline and label any hypothetical result. Incident commander must approve restoration separately; CAB must approve subsequent changes. Do not publish the candidate as contractual SLA. Rollback: revert the related commit; retain original evidence. No live calls or deployments.
