# Runbook: dispatch desk loses half its staff

## Detection

Rehearsed 2026-12-09 (`lab.faults on dispatch-short`, 3 minutes, normal
traffic). The queue wasn't at a clean baseline — it was still draining from
an earlier level-4 test (381 → 338 over the preceding ~5 minutes, full
staff) — but the signature was still clear: within 3 minutes of switching on
`dispatch-short`, the drain reversed into growth (338 → 390), even though
`unassigned` traffic was unremarkable (~0.16/s, nothing else degraded).
`desk-queue-short` was already failing throughout (queue well over the
50-complaint threshold from the earlier test), so a clean run from a
drained queue is still needed to time how fast the threshold alert itself
fires from a cold start — what's confirmed is the growth reversal, not yet
the alert's own latency.

## First check

- `lab.faults list` — confirm `dispatch-short`.
- A people failure, not code: check the rota (`docs/on-call-charter.md`) —
  planned absence or unplanned?
- Dashboard: queue growth rate; check whether `unassigned`/`sent back` is
  also elevated (e.g. concurrent with `triage-v2`) — the two compound.

## Rollback

```
docker compose exec gateway python -m lab.faults off dispatch-short
```

In production there's no command — pull in the secondary and the operations
lead to arrange available desk capacity. Do not assume people can be
borrowed from another team without checking its work and deadlines. Verify
that queue depth falls and actual desk throughput recovers. The five-minute
queue window can remain bad after the raw queue drops below 50.

## The work done wrong in between

Inspect the desk IDs and original deadlines, then follow affected records
through to an answer; an empty desk does not establish completion. The
lab's desk uses FIFO `LPOP`, not deadline-priority processing. A deadline
review can identify urgent work but does not change that implementation;
escalate it to the incident owner without silently reordering or resubmitting
complaints. Missing or expired records are unresolved evidence. Use the
[read-only fallback checks](../fallback-checks.md). During the
2026-12-09 rehearsal (`lab.faults on dispatch-short`, 3 minutes, level 1,
normal traffic, starting from a queue draining after an earlier level-4
test), desk queue depth grew from 338 to 390 (+52 complaints in 3 minutes).
Explicitly unmeasured: how many queued complaints were near their 15-day
deadline (`due_at` was not queried in Redis during that run), and cold-start
alert latency for `desk-queue-short` starting from a drained queue (<50).

## Re-evaluation or retraining trigger

None — capacity, not model or data. Worth revisiting if it recurs: is the
desk sized for its worst-case spillover (unassigned + sent-back + level-4
traffic), not just the average?

## Degradation

**Avoid level 4** — it sends the desk even more volume while short-staffed,
making this worse. Prefer whatever level keeps automated routing working.
Escalate immediately to the secondary when the queue/deadline guards in
[the degradation policy](../degradation.md) are reached; involve the
scenario's operations lead for capacity. The queue guard is **50 or more**,
or projected arrival there before the next check and intervention. Do not
wait for a shift change or an alert window while the lab's original
15-minute deadlines keep approaching. No fallback duration is authorized
by this runbook; a separate level change follows the degradation policy.

## Last rehearsed

2026-12-09, `lab.faults on dispatch-short`, 3 minutes: queue depth reversed
from draining (381 → 338) to growing (338 → 390). Alert-latency-from-cold
measurement still outstanding (see Detection).

### 2026-12-10 — clean-baseline L02 check

At level 1 in the isolated stub lab, `dispatch-short` was enabled from
18:39:59.655 to 18:44:44.946 CET (4m45.291s, including rollback time inside
the five-minute maximum). The prewritten hypothesis required the desk
five-minute SLI to remain at least 99%. All 57 samples showed 100%, queue
depth 0 and no firing alert. Counter snapshots showed seven reroutes and
seven team sendbacks, so the desk had work despite the empty sampled queue.

This clean-baseline run supports spare capacity under normal routing; it
does not cancel the 2026-12-09 backlog result. Check spillover and existing
backlog before assuming half staffing is enough. No alert fired, so its
cold-start latency is still unknown. No individual desk IDs were captured;
their deadline headroom and completion were not verified. All faults were
confirmed off at level 1 after the run. See the
[experiment and reviewed evidence](../exercises/2026-12-10-l02-ex1.md).
