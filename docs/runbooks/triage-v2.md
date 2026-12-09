# Runbook: new triage prompt uses the regulator's 2023 category names

## Detection

Silent at the infra level — the LLM answers normally. Shows up in
`reached-a-team` (the product name no longer matches the routing table, so
the complaint goes to `unassigned`) and later in `routed-right` (a team
sends back what slipped through as a wrong-but-valid name). [measure on lab:
time to `reached-a-team` alert, `routed-right` drift over the next hour,
date.]

## First check

- `lab.faults list` — confirm `triage-v2`, not `llm-malformed` (that fails
  at the JSON level, not the category-name level).
- In production: did the prompt version and the routing table's version
  change together? This is a version mismatch between the two, not a broken
  prompt.
- Dashboard: a jump in `unassigned` right after the change.

## Rollback

```
docker compose exec gateway python -m lab.faults off triage-v2
```

Stands in for reverting the prompt deploy (or updating the routing table,
whichever ships faster). Verify: `unassigned` share and `reached-a-team`
return to normal.

## The work done wrong in between

`unassigned` complaints are visible and already queued at the desk — re-triage
by hand, prioritise by deadline. Harder case: complaints routed to a
wrong-but-valid product only surface via `routed-right` once a team sends
them back — check `routing_sent_back_total` for a spike after rollback, not
just the queue. [measure on lab: counts during one run.]

## Re-evaluation or retraining trigger

A vocabulary problem: keep the prompt's category names and the routing
table's keys in lock-step whenever either changes. If this recurs, the real
fix is a shared, versioned vocabulary both read, so they can't drift apart
silently again.

## Degradation

Only to level 3 if the routing table can't be fixed quickly — rollback is
almost always faster. On-call decides; should last minutes, not hours.
Keyword rules are a worse fallback here than for `llm-overloaded`, since the
problem is vocabulary, not LLM availability.

## Last rehearsed

[measure on lab: switch on, watch the dashboard, date, time to alert,
`unassigned` count before rollback.]
