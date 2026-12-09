# Runbook: new triage prompt uses the regulator's 2023 category names

## Detection

Rehearsed 2026-12-09 (`lab.faults on triage-v2`, 2.5 minutes, normal
traffic): `reached-a-team` fast-burned from 100% to 85.9% (well under the
99.9% objective) — `unassigned` outcomes jumped from 0 to ~0.27/s.
`routed-right` barely moved (98.3%, vs. 100% baseline) in this window, as
expected: a team sending a complaint back takes half a day to two days of
simulated time, longer than this rehearsal ran, so that signal lags further
behind and is the one to recheck hours later, not during the initial
incident.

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

2026-12-09, `lab.faults on triage-v2`, 2.5 minutes, normal traffic:
`reached-a-team` 100% → 85.9%; `unassigned` rate 0 → ~0.27/s;
`routed-right` barely moved (98.3%) in this short a window.
