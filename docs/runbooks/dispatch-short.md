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

In production there's no command — pull in the secondary, or borrow people
from a team queue if urgent. Verify: queue depth falls, `desk-queue-short`
stops burning.

## The work done wrong in between

Nothing lost — every complaint is still queued, just older. Triage by
deadline once staffing is restored, not first-in-first-out. During the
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
On-call decides whether to escalate to the secondary or borrow staff;
resolve within a shift, given the 15-day deadline this backlog eats into.

## Last rehearsed

2026-12-09, `lab.faults on dispatch-short`, 3 minutes: queue depth reversed
from draining (381 → 338) to growing (338 → 390). Alert-latency-from-cold
measurement still outstanding (see Detection).
