# LLM overload rehearsal evidence for the group runbook

This evidence appendix supplements the group's provider-failure runbook.
It uses Ali's supplied terminal output, screenshots and saved recovery
snapshot. At the final observation, all 13 captured failed complaints had
been answered: three within their original deadlines and ten late.

## Conditions and measurements

Date: 2026-12-10, Europe/Paris (CET). LLM mode: stub. Degradation level: 1.
The baseline reported zero existing failed complaints. Only llm-overloaded
was enabled during the experiment; all faults were confirmed OFF afterwards.

| Observation time (CET) | Evidence |
|---|---|
| Around 16:34 | Five-minute success indicators: triaged-in-time 100%, valid-triage 100%, reached-a-team 100%, answered-in-time 98.74%. |
| Around 16:34 | Successful final application-level LLM calls per minute: triage 111.25, drafter 111.66. Only ok outcomes were displayed. These are not counts of every underlying HTTP retry. |
| 16:41:36 | llm-overloaded confirmed ON. |
| 16:46:36 | llm-overloaded confirmed OFF; all other faults OFF, level 1. Observed fault duration: five minutes. |
| Around 16:47 | Five-minute failed-triage rate: 2.45398 failures per minute. This rolling window includes the fault period; it does not establish that new failures continued after rollback. |
| After rollback; capture time is stored in the manifest | Captured 13 newly observed failed records relative to the zero-failure baseline. This is the captured recovery set, not a transactional census of every incident outcome. |
| Canary status observation; exact observation time not supplied | One captured complaint was routed to collections. Original receipt and deadline matched capture. answered_at and within_deadline were null, so an answer had not yet been established. A repeat replay returned already_attempted. |
| 17:24:12 | Final status observation: all 13 captured complaints answered, three within their original deadlines and ten late. No original receipt or deadline timestamps changed. All 13 replay results were already_attempted; this invocation did not enqueue them again. |

## Queries used

```promql
100 * (1 - slo:error_ratio{window="5m",slo=~"triaged-in-time|valid-triage|reached-a-team|answered-in-time"})
```

```promql
sum by (service, outcome) (rate(llm_requests_total[5m])) * 60
```

```promql
sum(rate(triage_outcomes_total{outcome="failed"}[5m])) * 60
```

The screenshot of firing alerts displayed SLOBurn1x tickets for reached-a-team
and desk-queue-short. Its evaluation time was not established. We cannot
attribute those tickets to this experiment or claim a measured detection
latency from that screenshot.

## Handling the captured failed work

Provider rollback restores the opportunity for new calls to succeed. It does
not itself requeue records already marked triage_failed. The triage worker
has removed those IDs from its input queue before the provider failure.

Our temporary helper is an implementation chosen for this rehearsal, not a
tool supplied or mandated by the teacher. It captures metadata, previews
eligibility, and permits one recovery enqueue per captured ID. It checks
that faults are OFF and level 1 is active, preserves the original receipt,
deadline and expiry, and skips records already marked as attempted. It does
not guarantee application-level exactly-once processing or undo deadline
breaches.

Ali followed the captured IDs through to their answers. An empty dispatch
queue or status routed alone would not have established completion. The
final snapshot contains an answered status and answered_at value for every
captured ID, with no missing records or receipt/deadline mismatches.

Recovery of this captured set is complete. Its deadline impact remains:
ten answers were late. A later answer does not undo a missed deadline.
These observations alone do not establish that overload caused every late
answer, or that all complaints outside this captured set were unaffected.

Manifest: llm-overload-failed-20261210-164636.json

Manifest payload SHA-256:
0700ef2dd02f2eb668e98cf7d701fdcf34c61dfc8ed1e1b9d34e536752a38db3

## Saved recovery evidence and limits

The saved snapshot directory is snapshot-20261210T162407Z.LBJHrA, under
rehearsal-evidence/llm-overload-20261210-164636 alongside the group repository.
It includes baseline.json, manifest.json, llm_recovery.py, replay.json,
status.json and observation timestamps. The final observation timestamp is
2026-12-10T16:24:12Z, equivalent to 17:24:12 CET.

The manifest payload hash was verified, and its 13 IDs exactly match the
status snapshot. All records have recovery markers. The saved record
timestamps place recovery enqueues between 16:51:39 and 16:55:00 CET, and
answers between 16:56:06 and 17:06:22 CET. These are stored event timestamps,
rounded to seconds; completion was first confirmed from the supplied final
snapshot at 17:24:12 CET.

| Final check | Result |
|---|---|
| Captured IDs checked | 13 |
| Answered | 13 |
| Within original deadline | 3 |
| After original deadline | 10 |
| Still routed, queued or failed | 0 |
| Missing captured records | 0 |
| Receipt/deadline timestamp mismatches | 0 |
| Replay results in this final invocation | 13 already_attempted |

The 3-of-13 timely result describes this selected failed cohort. It is not
the platform-wide answered-in-time SLI. Full fault-period four-SLI readings
and exact alert detection latency were not established from the supplied
evidence. The evidence does not establish full 30-day SLO attainment.
