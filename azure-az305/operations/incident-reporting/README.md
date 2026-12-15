# Incident communications evidence gate

AI-assisted reference work; synthetic data only. Maturity: implemented, runtime validation pending. Python 3.11+, standard library. No Azure credentials or network calls.

```mermaid
flowchart LR
 A[Incident snapshot] --> B[Chronology and evidence checks]
 B --> C[JSON executive update]
 C --> D[Human incident commander review]
```

Run from this directory: `python report.py example.json` and `python -m unittest -v`. The JSON output includes elapsed minutes, overdue update flag, service impact, owner, next action and missing restoration evidence. Invalid input exits 2. A restoration candidate is not closure authorization. Evidence flags are assertions supplied by operators, not independently verified telemetry. Priority is supplied by the incident commander, not inferred. No SLA compliance claim is made. Rollback: revert the code commit and retain the original incident record. Never put customer data in this repository.

See [runbook](RUNBOOK.md) for the synthetic incident exercise.

Communications escalation: the output includes nonnegative overdue seconds, an illustrative threshold (P1: 5 minutes; P2: 15 minutes), and an escalation flag inclusive of the threshold. At the exact update deadline, the update is due but not yet escalated. These thresholds are synthetic policy assumptions, not contractual SLAs. The flag does not send notifications.

## Supplier acknowledgement gate

Optional `supplier` object: `reference` and `owner` are nonblank strings, `response_due` is a timezone-aware ISO timestamp no earlier than incident opening, and `acknowledged` is an explicit boolean. At or after the deadline an unacknowledged supplier sets `supplier_escalation_required` to true. Acknowledgement suppresses this flag, but does not prove resolution or SLA compliance. Omit the object when no supplier is involved. The report returns the supplier reference, owner, original response deadline and acknowledgement status. All four fields are null when no supplier is involved. Retain the original input for handover; a false acknowledgement is distinct from null (not applicable). See the supplier exercise in the runbook. No notifications are sent.

## Executive decision view

Run `python executive.py example.json` to produce a concise JSON briefing from the same validated snapshot. The view preserves impact, owner, next action and update deadline, and adds `decisions_required` and `closure_authorized` (always false). Communications escalation takes precedence over a routine update reminder; supplier escalation and missing evidence are independent decisions. See [executive regression cases](test_executive.py) and the [runbook](RUNBOOK.md). The view is not an SLA calculation or an independently verified restoration record. Invalid input exits 2; retain the original snapshot for detailed handover.

## Timestamped restoration assurance

Run `python assurance.py snapshot.json --max-age-minutes 30` with a synthetic incident snapshot containing an `evidence_records` object. Required keys are telemetry, service_probe and owner_approval; each record needs a nonblank reference and timezone-aware observed_at timestamp between incident opening and as_of. When a supplier is involved, add a supplier record with explicit JSON boolean restored: true. Acknowledgement alone never proves restoration. The freshness boundary is inclusive; stale or future evidence blocks restoration candidacy. Invalid input exits 2; an investigating result is valid JSON, not a process failure.

Synthetic exercise: at 12:30 UTC, telemetry observed at 12:00 is stale under a 15-minute policy; a fresh failed application probe and a fresh supplier acknowledgement without restoration produce three independent evidence gaps. Keep the incident investigating, request new telemetry, assign probe remediation and request supplier restoration evidence. Re-evaluate with a new snapshot; never overwrite historical evidence. Closure remains a human decision. Run `python -m unittest -v test_assurance` for regression coverage. Roll back via a normal revert commit, not history rewriting. No live systems are contacted.

## Shift handover

See [handover runbook](HANDOVER.md), [synthetic fixture](handover-example.json) and [regression tests](test_handover.py). The handover CLI combines the timestamped executive brief with owned actions and never authorizes closure.

## SLA clock

See [SLA runbook](SLA.md), [clock implementation](sla_clock.py) and [regression tests](test_sla_clock.py). Run `python -m unittest -v test_sla_clock` from this directory. The clock accepts timezone-aware opening, observation and optional restoration timestamps plus a positive integer target in minutes. Exact deadline is not a breach. A supplied restoration timestamp stops the clock but is not independently authorized; keep the clock running until incident command validates restoration. Targets are synthetic, not contractual. No network calls or notifications occur.

## Handover acceptance CLI

See [offline CLI runbook](handover_acceptance_cli.md), [implementation](handover_acceptance_cli.py) and [tests](test_handover_acceptance_cli.py). Experimental; execution not yet verified.

## Offline regression acceptance

See [verification runbook](VERIFICATION.md) and [runner](verify_regressions.py). Experimental; runtime evidence must be recorded separately.
