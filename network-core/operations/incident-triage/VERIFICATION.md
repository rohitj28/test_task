# Offline regression acceptance
AI-assisted synthetic reference. Experimental; execution pending. Python 3.11+, standard library.

Run `python verify_regressions.py` from this directory. The runner discovers local unittest cases and propagates the process exit code. Review the actual test count and failures; zero discovered tests is not acceptance. No device or cloud calls are intended; inspect tests before running.

```mermaid
flowchart LR
 A[Synthetic fixtures] --> B[Local unittest discovery]
 B --> C[Exit code and test log]
 C --> D[Human acceptance]
```

Exercise: run the suite before using supplier_ticket_batch_cli.py for a synthetic incident. A failing test blocks acceptance, not incident response. Preserve logs, assign an owner, and continue manual evidence review. Rollback by reverting this commit. No live deployment.
