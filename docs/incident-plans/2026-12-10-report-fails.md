# Planned project incident: report failure

Pre-run plan, 2026-12-10. No incident result is asserted here. This is
distinct from the completed mystery (`llm-slow + trace-context-lost`).
The plan and [report runbook](../runbooks/report-fails.md) must be committed
before injection. Save actual baseline and control receipts externally.

Ali is primary; Ali designated Julia as secondary. No acknowledgement or
participation by Julia is claimed. Only the isolated `ops-ghv-l02-upgrade`
stub lab is in scope. The original L01 runtime remains separate.

| Field | Before-run decision |
|---|---|
| Steady state | All faults OFF, level 1; fresh successful scrapes and active complaint traffic; triage and dispatch queues zero; current routing and drafting recovered; a genuine recent report success with stored output. Verify the actual report cadence/deadline are 300/120 seconds. Save inherited alerts and residual mystery SLI effects separately. Abort setup if these conditions are not met. |
| Hypothesis | During at least 600 measured seconds with only `report-fails` enabled, at least one nonempty scheduled report fails before output completion, while complaint queues remain below their guards. Following rollback, the next naturally scheduled successful report covers the failed reporting interval, with aggregate rows equal to the exact available answered-ID count for its stored bounds. |
| Injection | Enable only `report-fails` at level 1. Measure 600 seconds from acknowledged ON, then disable it. An independent watchdog requests cleanup by 610 seconds if the main observer fails; verify actual OFF time. Do not extend automatically if no failed run is observed. No fallback-level, arrival-rate, sampler, privacy, retention or service-restart changes. |
| Blast radius | The lab's reporting output and its SLO. The report worker reads answered records and writes separate report keys/metrics; it does not modify complaint state or queues. Shared-resource effects remain monitored. No real regulator or customer receives a report. |
| Abort condition | End exposure on triage queue >=100, desk >=50, a new terminal triage failure, a new customer-path page not present in the baseline, essential telemetry or active traffic loss, or loss of observation/heartbeat. The expected report alert is evidence, not an abort by itself. Any early stop is recorded as incomplete for the course's ten-minute duration requirement. |
| Result | Pending. Record actual exposure, failed/late/successful run counts, output freshness, alert observations, independent traces/logs, rollback and catch-up proof. |

The previous mystery receipt cohort continues read-only answer follow-up
in parallel. Its window and IDs remain frozen. Prior delayed or late
answers retain that attribution; their appearance in a report does not
mean this reporting fault caused their delay. Do not wait merely for a
long-window inherited alert to clear, or claim a clean full-platform SLI
baseline while those outcomes remain in rolling windows.

Capture the latest successful output before injection and recheck its
hash during failures. Preserve `batch_runs_total` by outcome, last-success,
duration, reported-row counter, report scrape health, selected SLI/alerts
and complaint-processing signals every five seconds. Record actual failed
batch logs/trace IDs; elapsed exposure alone is not evidence that a batch
executed. An empty answered set can complete even with the fault enabled.

After OFF, leave scheduling intact and observe the next healthy report.
Verify the runbook's exact-boundary coverage, output hash, genuine success
and absence of restart. Keep both old and new aggregate output documents
outside the repository; retain reviewed metadata in the hand-in evidence.
The scheduled interval can add up to five minutes before recovery begins.

Impact is failed/delayed reporting runs and reporting windows, not failed
customer answers. For the report SLO's 95% objective, a verified continuous
300-second schedule projects 8,640 runs per 30 real days and an allowance
of 432 bad runs. Actual failures divided by 432 is a projection-based
budget share, not measured 30-day attainment. Record actual event counts
and any missing observation separately.

The resulting post-mortem must cite timed telemetry for its claims. Use
an observed gap to justify the original dashboard panel; report freshness
is a candidate until results establish its value. This incident is separate
from the [completed dispatch chaos experiment](../chaos/001-dispatch-short.md).
