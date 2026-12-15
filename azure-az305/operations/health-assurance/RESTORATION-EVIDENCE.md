# Azure resource restoration evidence gate
AI-assisted reference work; synthetic only. Experimental, runtime validation pending. Python 3.11+ standard library.

```mermaid
flowchart LR
 A[Restoration timestamp] --> C[Evidence gate]
 B[Independent probe records] --> C
 C --> D[Human review]
```

Run `python restoration_evidence.py restoration-evidence.json` (expected candidate true, exit 0); run `python -m unittest test_restoration_evidence -v`. Exit 2 means insufficient evidence. Input is expected IDs, restoration timestamp and probe records; output lists blocked IDs. Two distinct source labels are required after restoration. Source labels are not authenticated; future timestamps, later failures and probe freshness are not assessed. This is only a supplemental evidence count, never closure approval. Use existing health assurance first, validate source independence and current service health, obtain owner approval and record incident evidence. Rollback: revert this commit; no infrastructure changes.
