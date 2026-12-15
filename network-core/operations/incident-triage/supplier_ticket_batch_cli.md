# Offline evidence CLI

AI-assisted synthetic reference; experimental, runtime validation pending. Python 3.11+ standard library. No network access.

Run `python supplier_ticket_batch_cli.py supplier_ticket_batch.json` from this directory. Exit 0 means assessment completed, not approval; inspect JSON flags. Exit 2 means input could not be assessed; retain evidence and escalate manually. Run `python -m unittest -v test_supplier_ticket_batch_cli` for malformed JSON, wrong shape and fixture checks.

Input file → JSON validation → existing assessment engine → human review. No changes to devices, tickets or incident ownership. Rollback: revert this commit normally. Do not overwrite source evidence.
