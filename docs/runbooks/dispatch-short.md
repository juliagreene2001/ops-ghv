# Runbook: dispatch desk loses half its staff

## Detection

`desk-queue-short` burns first (5-minute windows with `dispatch_queue_depth`
≥ 50) — the desk catches every `unassigned`, every sent-back complaint, and
(at level 4) everything. `answered-in-time` burns later, once the backlog
is old enough to miss deadlines; by design that one only opens a ticket.
[measure on lab: time to `desk-queue-short` alert, time to first deadline
breach, date.]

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
deadline once staffing is restored, not first-in-first-out. [measure on
lab: queue depth reached, how many complaints were near their deadline.]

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

[measure on lab: switch on, watch the dashboard, date, time to alert, queue
depth reached before rollback.]
