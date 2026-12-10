# Runbook: new triage prompt uses the regulator's 2023 category names

## Detection

Rehearsed 2026-12-09 (`lab.faults on triage-v2`, 2.5 minutes, level 1,
normal traffic): `reached-a-team` fast-burned from 100% to 85.9% (well under
the 99.9% objective) — `unassigned` outcomes jumped from 0 to ~0.27/s.
`routed-right` stayed at 98.3% (still above its 98% objective). In the lab
(`DAY_SECONDS=60` in `lab/world.py`), a team's 0.5–2 simulated business days
to pick up and send back a misrouted complaint is **30–120 real seconds** —
so sendbacks *do* fall within a 2.5-minute (150-second) rehearsal, not hours
later. `routed-right` barely moved during this run because `triage-v2`'s
renamed 2023 products are unknown to `ROUTING` and become `unassigned`
(counted by `reached-a-team`, excluded from `routed-right`'s denominator)
rather than colliding with another team's valid routing key, while the four
unchanged product names continued to route normally aside from the stand-in's
baseline 1% mistake rate (with a 30–120 s lag in the lab; in production
without clock compression, sendbacks lag by 0.5–2 real business days).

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
just the queue. During the 2026-12-09 rehearsal (`lab.faults on triage-v2`,
2.5 minutes, level 1, normal traffic), `unassigned` outcomes ran at ~0.27/s
(roughly ~40 unassigned complaints over 150 s at that rate) while
`routed-right` stayed at 98.3%. Explicitly unmeasured: the exact count of
`unassigned` complaints in Redis and the exact post-rollback
`routing_sent_back_total` delta were not captured separately during that run
and remain open for a follow-up lab measurement.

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

2026-12-09, `lab.faults on triage-v2`, 2.5 minutes, level 1, normal traffic:
`reached-a-team` 100% → 85.9%; `unassigned` rate 0 → ~0.27/s;
`routed-right` stayed at 98.3% (within the 30–120 s real-time sendback
window in the lab, because renamed 2023 categories went to `unassigned`
rather than a wrong valid team).
