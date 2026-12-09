# Runbook: dispatch desk loses half its staff

## Detection

*Which alert fires, on which SLO, after how long: measured on our lab.*

`desk-queue-short` (infrastructure, window-based: the share of 5-minute
windows in which `dispatch_queue_depth` stayed under 50) burns first, since
the desk is where every `unassigned` complaint, every complaint sent back by
a team, and (at degradation level 4) every complaint at all ends up.
`answered-in-time` (business outcome) burns later, once the backlog is old
enough to start missing 15-business-day deadlines — by design this one only
opens a ticket, never pages, since the cause is already paging by then.
[measure on lab: switch `dispatch-short` on, time how long until
`desk-queue-short`'s alert fires, and separately how long until
`complaint_deadlines_total{result="breached"}` starts moving, with the
date.]

## First check

- `docker compose exec gateway python -m lab.faults list` — confirm
  `dispatch-short` is on.
- This is a people failure, not a code one: the first check is not a deploy
  log but the rota itself (`docs/on-call-charter.md`) — is this a planned
  gap (holiday, illness already known about) or unplanned?
- Look at the "Dispatch desk queue" dashboard panel for how fast it's
  growing, and at "Where triage sent complaints" / "Sent back or
  unassigned" to see whether the desk is short-staffed on top of an already
  elevated `unassigned` or `sent back` rate (for example, concurrent with
  `triage-v2` or a bad routing table) — the two compound.

## Rollback

```
docker compose exec gateway python -m lab.faults off dispatch-short
```

In the lab this just restores the simulated staffing; in production there
is no command — the rollback is operational: pull in the secondary from the
rota, or temporarily move people from another team's queue to dispatch if
the backlog is urgent enough. Verify: the queue depth in the dashboard
stops growing and starts falling, and `desk-queue-short` stops burning.

## The work done wrong in between

Nothing is lost — every complaint that reached the desk is still in its
queue, just older. The work is purely triage-by-priority once staffing is
restored: sort the backlog by deadline (`complaint:{id}` records in Redis
carry `received_at`) and clear the ones closest to breaching first, not
first-in-first-out. [measure on lab: during one timed run of
`dispatch-short`, record how deep the queue got and how many complaints in
it were within [N] minutes of their deadline.]

## Re-evaluation or retraining trigger

None — this is a staffing/capacity problem, not a model or data problem.
The thing to revisit if it recurs is capacity planning for the desk itself:
how much of its normal load is unavoidable "spillover" from triage
(`unassigned`, `rules` at level 3, `dispatch` at level 4) versus from teams
sending complaints back, and whether the desk is sized for the worst case of
those, not just the average.

## Degradation

This failure is itself a reason to **avoid** moving to degradation level 4
(everything to the dispatch desk) — that would send the desk even more
volume while it has fewer people to handle it, making the compounding effect
above worse. If the desk is short-staffed, prefer staying at whatever level
keeps automated routing working (level 1–3) so the desk only sees its usual
spillover. The on-call engineer decides whether the backlog is large enough
to escalate to the secondary or to borrow staff from a team queue, and this
should be resolved on the timescale of a shift (hours), not left to the next
day, given the 15-business-day deadline this backlog eats into.

## Last rehearsed

[measure on lab: run `docker compose exec gateway python -m lab.faults on
dispatch-short`, watch the dashboard, write the date, how long until
`desk-queue-short` alerted, and how deep the queue got before rollback.]
