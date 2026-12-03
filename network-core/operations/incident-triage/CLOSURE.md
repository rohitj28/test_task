# Integrated incident closure gate
AI-assisted synthetic reference; Python 3.10+, standard library. Regression execution pending; no live validation.

```mermaid
flowchart LR
 A[Incident record] --> B[Executive and communications review]
 A --> C[Timestamped restoration evidence]
 B --> D[Combined gate]
 C --> D
 D --> E[Human closure review]
```

Run `python closure_gate.py closure-example.json` and `python -m unittest -v test_closure_gate` from this directory. Expected example: closure_review_candidate true, human_approval_required true. A stale probe, overdue update, or missing attestation blocks review. Clock disagreement and restoration before incident opening are invalid inputs. Escalate stale evidence to technical lead, overdue updates to communications owner, and missing supplier evidence to supplier owner. Do not close the incident automatically. The 30-minute observation and 15-minute freshness thresholds are illustrative, not contractual. Evidence references are not authenticated. Rollback: revert the relevant commits, retaining incident records. No device or message delivery integration.
