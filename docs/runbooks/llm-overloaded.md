# Runbook: LLM provider overloaded or unreachable

## Detection

`valid-triage` and `reached-a-team` both burn: an unreachable provider
raises an exception in `process()` (`lab/triage.py`), caught and written as
`status=triage_failed`, counted as `triage_outcomes_total{outcome="failed"}`
— not `invalid`, so it looks like attempts never completing, not a
validation error. [measure on lab: time to fast-burn alert, date.]

## First check

- `lab.faults list` — is `llm-overloaded`/`llm-slow` on (us, in the lab) or
  is the real provider down?
- `docker compose logs llm triage` for the caught exception.
- Anything just deployed to `triage` or the prompt? If so, check
  `triage-v2.md` instead.

## Rollback

Nothing of ours to roll back — the provider is external. Degrade instead:

```
docker compose exec gateway python -m lab.faults level 3
```

Verify: `failed` outcomes replace with `rules` outcomes on the dashboard,
`valid-triage`/`reached-a-team` stop burning. Turn the switch back off if
testing: `lab.faults off llm-overloaded`.

## The work done wrong in between

Complaints hit during the outage sit at `status=triage_failed` in Redis,
unretried and on no team's queue, still aging toward their deadline. Once
recovered: find them by status and re-triage by hand, prioritising by
deadline. [measure on lab: count reached `triage_failed` during one run,
oldest one's distance to deadline.]

## Re-evaluation or retraining trigger

None — availability, not data. Worth revisiting only if it recurs often
enough that level-3 keyword rules (62.7% right) run a meaningful share of
the month; then consider a second provider or investing in the rules
themselves.

## Degradation

Level 3 as soon as confirmed and expected to last past a few minutes — level
2 still calls the same LLM and would keep failing. On-call decides alone.
>20% of a day's budget for [measure on lab] triggers a post-mortem
regardless. Hold level 3 until the provider is confirmed healthy, then
return to level 1.

## Last rehearsed

[measure on lab: switch on, watch the dashboard, date, time to alert, count
of `triage_failed` before degrading.]
