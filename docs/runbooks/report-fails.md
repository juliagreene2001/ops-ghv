# Runbook: report crashes before completion

## Detection and first check

The report is a batch job, not an HTTP request. Check
`batch_runs_total` by `outcome`, `batch_last_success_timestamp_seconds`,
`up{job="workers",instance="report:9100"}`, and the `report-on-time`
SLI/alerts. In Loki, use `{service_name="report"} |= "report failed"`;
in Tempo, use `{ resource.service.name = "report" && status = error }`.
Record the failed run's actual timestamp and trace ID.

Verify the effective `REPORT_INTERVAL` and `REPORT_DEADLINE` values:
their defaults are 300 and 120 real seconds. The 120 seconds measure a
run's execution deadline, not the age of the last successful output.
The last-success gauge initializes at startup, so require a real success
counter/log and stored output before treating its value as a success.
`batch_duration_seconds` remains at the previous value when this fault
throws; a low duration gauge does not show that the failed run completed.

Save the latest stored `report:*` document's key, exact `from`/`to`,
aggregate row count and SHA256. These reports contain aggregate counts;
complaint text is unnecessary for this diagnosis. Check whether a recent
release or the lab's `report-fails` switch caused the exception. An up
worker and healthy HTTP traffic do not establish that a report was written.

## Containment and rollback

For this injected fault, in the intended Compose project:

```bash
docker compose exec -T gateway python -m lab.faults off report-fails
```

Verify OFF and keep the normal worker running. Do not restart it or call
`run_once` manually to make the status look healthy: startup resets the
in-memory `since` watermark, while an ad hoc run is not proof of recovery
by the scheduled loop. The LLM fallback levels do not repair this batch
exception. During an unresolved real reporting incident, the primary
coordinates with the reporting owner on a verified corrected report and
the required delivery deadline; do not claim delivery from a green process.

## The work missed in between

This fault raises before the output, row counter and last-success gauge
are updated. A crashed run leaves `since` unchanged, so the next normal
scheduled run can cover the accumulated answered period. A completed
**late** run returns normally and advances `since`; that is a different
path and must not be described as the crash behaviour.

The primary follows recovery through the next scheduled run. At the
default cadence, it may start up to 300 seconds after rollback. Verify:

1. A real `success` increment, `report written` log/trace, advanced
   last-success timestamp, and completion within the configured deadline.
2. A new stored report whose `from` is at or just before the previous
   successful report's `to`, and whose `to` is after the failed runs.
   Preserve the exact boundaries: the outer scheduling timestamp and
   inner report timestamp differ slightly, so exact equality is not required.
3. The sum of the report's aggregate complaint counts equals the number
   of available answered IDs in its exact inclusive `[from,to]` range.
   Record both counts and the output hash. Investigate gaps, unknown fields
   or missing records; do not silently relabel them as complete coverage.
4. The earlier output remains unchanged and the report process did not
   restart. Keep the failed-run evidence even after successful catch-up.

Reporting catch-up is separate from complaint delivery. A count of
reported complaints does not prove they were answered on time. This job
reads answered records and writes separate report keys; it does not
repair, replay or alter individual complaint records.

## Rehearsal status

2026-12-10: rehearsed for a measured 600.009–600.285 seconds at level 1
in the isolated L02 stub lab. Two scheduled reports failed; all faults
were verified OFF at 20:10:27.318 CET. The next normal report completed
at 20:14:23.409 CET in 0.135s. Its 12 aggregate rows counted 1,794 complaints, matching the exact
answered-ID count for its stored bounds; the prior output stayed
unchanged and the worker did not restart. The cumulative missed reporting
window contained 1,217 answered complaints; the remaining 577 belonged
to the subsequent normal interval.

The run confirmed that worker health and the previous duration gauge do
not establish batch completion. Check the new freshness panel alongside
run outcomes. Its 420s guide combines the verified 300s cadence and 120s
execution allowance, and must change if those settings change. Preserve
undefined short-window ratios and allow trace-ingestion grace before
declaring missing evidence. See the [post-mortem and receipt](../postmortems/2026-12-10-report-fails.md).
