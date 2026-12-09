# Runbook: LLM provider overloaded or unreachable

## Detection

Rehearsed 2026-12-09 (`lab.faults on llm-overloaded`, 2.5 minutes, normal
traffic) — the result contradicts the obvious guess:

- `valid-triage` and `reached-a-team` **stayed at 100%**. A 529 raises an
  exception before `read_with_llm()` ever records an "invalid" attempt, and
  `reached-a-team`'s denominator (`outcome=~"routed|unassigned|rules"`)
  doesn't include the `dispatch` or `failed` outcomes this failure actually
  produces — so neither headline SLI moves at all.
- **`triaged-in-time` is the one that burns**, and slowly: 99.89% baseline
  → 98.9% after 2.5 minutes. A `triage_failed` complaint never calls
  `route()`, so it never reaches the 60 s histogram's numerator — it's not
  late, it's permanently absent, which only shows up as the ratio drifting
  down as more complaints accumulate that way.
- 8 of ~4,046 complaints ended up stuck at `status=triage_failed` in that
  window (visible only in Redis, not a metric): `redis-cli keys
  "complaint:*"` then check `status`.

Watch `triaged-in-time`'s slow drift, not a fast burn on `valid-triage`/
`reached-a-team` — this is a real gap in the SLO set, worth a follow-up ADR
(see `docs/adr/0001-slo-objectives.md`'s "to watch").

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

2026-12-09, `lab.faults on llm-overloaded`, 2.5 minutes, normal traffic:
`triaged-in-time` drifted 99.89% → 98.9%; `valid-triage`/`reached-a-team`
did not move (see Detection); 8 complaints stuck at `triage_failed`.
