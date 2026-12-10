# Scheduled reports failed while the worker stayed up

## Summary

On 10 December 2026, we ran the preplanned `report-fails` incident in the
isolated `ops-ghv-l02-upgrade` stub lab. The fault was acknowledged ON at
**20:00:27.030 CET** and verified OFF at **20:10:27.318 CET**. Monotonic
timestamps bound the exposure between **600.009 and 600.285 seconds**;
the full ten-minute requirement was met. Two naturally scheduled reports
failed. The next normal report succeeded at **20:14:23.409 CET**, and its
coverage was verified at 20:14:27.222. No worker restart or manual report
execution was used.

The [plan](../incident-plans/2026-12-10-report-fails.md) and
[runbook](../runbooks/report-fails.md) were committed as `a279b10` before
injection. This differs from Exercise 1's slow-LLM/context-loss mystery.
Ali was primary; Julia was the secondary designated by Ali. This record
does not assert Julia's acknowledgement, intervention or peer review.

The [reviewed evidence receipt](evidence/2026-12-10-report-fails.json)
contains the control times, query definitions, observations, trace IDs,
exact output bounds and hashes. Full local diagnostics are under
`rehearsal-evidence/l02-upgrade/report-incident/newrun/`.

## Impact

The first failed reporting window contained **608 answered complaints**;
the second, cumulative window contained **1,217**. These counts are not
additive. Their reporting was delayed; their answers already existed.
At 20:15:25 CET, read-only `ZCOUNT answered <since> <run-start-bound>`
checks gave the same count at both bounds of each uncertain run start:
608/608 and 1,217/1,217. The bounds come from each report span's start and
failure-log time, because the exact inner `run_once` timestamp was not
recorded. The receipt preserves those bounds and the retained `since`.

The catch-up report counted **1,794 complaints across 12 aggregate rows**,
including **577** answered
complaints from the normal interval after the second failed run. Therefore
1,794 is the recovery output size, not the number delayed by the fault.
Its row sum equalled the exact inclusive answered-ID count for
`[1796929163.2661126, 1796930063.2737067]`. The previous report's hash
remained unchanged. The new window began 0.0000827 seconds before the
previous end: no gap was observed, and exact watermark equality was not
assumed. This verifies available reporting coverage, not customer
timeliness or external regulatory delivery.

`sum by(outcome)(batch_runs_total)` changed from 20 successes to
20 successes/2 failures during exposure, then 21 successes/2 failures
after catch-up. The report objective is **95% over 30 days**. Assuming uninterrupted operation at the
verified 300-second cadence, that projects 8,640 runs and
432 allowed bad runs; **2 / 432 = 0.463% of the projected budget**.
This is not measured thirty-day attainment. The two observed fault-period
attempts both failed; an undefined five-minute ratio is not an event count.

All 120 five-second exposure samples had triage and dispatch queue depth
zero, report scrape health 1, and active traffic (minimum 1.545 requests/s).
No configured guard triggered. Queries were `max(triage_queue_depth)`,
`max(dispatch_queue_depth)`, `up`, the gateway traffic query in the receipt,
terminal triage outcomes and firing pages. Sampling cannot exclude brief
excursions. Earlier mystery effects and inherited alerts retain separate
attribution; this reporting fault did not rewrite complaint records.

## Timeline

All times below are CET; subtract one hour for UTC query bounds.

| Time | Observation and reproducible evidence |
|---|---|
| 20:00:27 | ON acknowledged; controls receipt. Actual report cadence/deadline verified as 300/120 seconds. |
| 20:04:22 | First sampled report five-minute ratio was `NaN`, before the first failure. Query: `1 - slo:error_ratio{slo="report-on-time",window="5m"}`. Sparse batch cadence and window edges matter. |
| 20:04:23 | Loki `report failed`; trace `3fa6a95bbe6167731cf0fd3085ac10f8`, ERROR span lasting 0.031s. |
| 20:06:27 | First observed age over 420s: `time() - max(batch_last_success_timestamp_seconds)`. Worker remained up. |
| 20:09:23 | Second `report failed`; trace `fc49552f681d9978b32d67972e5809a0`, ERROR span lasting 0.055s. |
| 20:09:37 | First sampled report ratio 0%; first observed `SLOBurn1x` report ticket. Query: `ALERTS{alertstate="firing",slo="report-on-time"}`. No report page observed. |
| 20:10:27 | OFF requested after 600.009s; all faults OFF verified, level 1. Independent watchdog no longer running after cleanup. |
| 20:14:23 | Scheduled `report written`; trace `151f24e6c02dfb0ad553c457ae0a7870`. Measured execution 0.135s, below 120s. |
| 20:14:27 | Success, advanced last-success timestamp, output hash/count/bounds and unchanged process start verified. Maximum sampled output age including recovery was 898.068s. |

For logs use `{service_name="report"}` in Loki over
**2026-12-10T19:00:00Z–19:15:00Z**. For failed traces use
`{ resource.service.name = "report" && status = error }`, or retrieve the
IDs directly in Tempo. Query Prometheus over the same window with a
five-second step. The successful trace was absent from the immediate
search and fetched directly at 20:16:01 CET after additional ingestion
grace; an early empty search did not establish trace loss. Stored receipts
preserve reviewed results after the lab's short raw-data retention expires.

## Contributing causes

The injected exception occurs halfway through a nonempty report, before
writing output or advancing the row counter, duration gauge and
last-success timestamp. The loop stays alive and retains its previous
`since`, allowing the next scheduled successful run to cover the gap.
This is the crash path in [report.py](../../lab/report.py); a completed
but late run advances `since` and is a different case.

HTTP panels cannot establish batch completion. The previous low duration
gauge also survived the failures, while a sparse five-minute success
ratio could be undefined. The first `NaN` preceded the fault's first
failed batch; we do not attribute every undefined value to the exception.
The observed gap justified the new output-freshness panel.

## What went well, what went wrong

The committed plan, scoped rollback and independent watchdog bounded
exposure. Logs and ERROR spans identified both crashes, while exact
stored-window counts established scheduled catch-up without restarting
the worker. Existing output remained intact.

The earlier dashboard could show a live worker and quiet HTTP signals
without answering whether reporting output was current. Short-window
ratios needed event and freshness evidence. Immediate trace search also
needed ingestion grace. A healthy process, empty queue or successful
catch-up does not establish timely customer answers or report delivery
outside this lab.

## Actions

| Action | Owner role | Target date | Status |
|---|---|---|---|
| Add output age with genuine-success and scrape-health gates, plus report trace/log links. | Platform/reliability — Ali | 2026-12-10 | Implemented and provisioned; query, five-row layout and link checks passed. See [dashboard documentation](../dashboard.md). |
| Record exact-window count/hash verification and the no-restart scheduled-recovery procedure. | Platform/reliability — Ali | 2026-12-10 | Added to the [report runbook](../runbooks/report-fails.md), with this dated rehearsal result. |
| Independently review the upgrade and incident evidence before merge. | Product owner / release approver — Julia, subject to independence check | 2026-12-11 | Pending actual human review; the date is our proposed target, not a completed approval or course deadline. |
| Review the reporting-output freshness guide and define external delivery evidence before any production adaptation. | Product owner, with risk/governance consulted | 2026-12-11 | Pending. The 420s guide is 300s cadence plus 120s run allowance; it is not a new SLO or proof of a real regulatory deadline. |
