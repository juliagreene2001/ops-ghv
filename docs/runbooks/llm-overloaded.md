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

Verify recovery on signals that actually move (do **not** watch
`valid-triage` or `reached-a-team`, which stayed at 100% throughout this
fault — see Detection):

- New `triage_outcomes_total{outcome="failed"}` increments stop (the
  `failed` rate drops to 0 on the "Where triage sent complaints" graph).
- `triage_outcomes_total{outcome="rules"}` rises to match incoming
  complaint traffic and `degradation_level` reads `3`, confirming
  rules-based triage is actively processing newly arriving complaints.
- `triaged-in-time` stops drifting downward as new complaints resume
  reaching team queues within 60 s.

If rehearsing on the lab, turn the switch off afterward
(`docker compose exec gateway python -m lab.faults off llm-overloaded`) and
return to level 1 once the provider is confirmed healthy.

## The work done wrong in between

Degrading to level 3 only protects **newly arriving** complaints. Complaints
that hit 529 during the outage remain at `status=triage_failed` in Redis,
unretried and outside every team queue, still aging toward their 15-day
deadline.

- **Owner:** Primary on-call engineer handling the incident (or secondary if
  escalated per `docs/on-call-charter.md`).
- **Action:** Once level 3 is active (or level 1 is restored), run a
  deadline-ordered requeue sweep to push every `triage_failed` complaint
  back onto `queue:triage` so `lab/triage.py` routes it (earliest `due_at`
  first):

```bash
docker compose exec gateway python -c '
from lab.common import REDIS
stuck = []
for key in REDIS.scan_iter("complaint:*"):
    status, due = REDIS.hmget(key, "status", "due_at")
    if status == "triage_failed":
        stuck.append((float(due or 0), key.split(":", 1)[1]))
for _, cid in sorted(stuck):
    REDIS.hset(f"complaint:{cid}", "status", "received")
    REDIS.rpush("queue:triage", cid)
print(f"requeued {len(stuck)} triage_failed complaints")
'
```

- **Verify:** Re-run the scan (without pushing) after a few seconds and
  confirm `0` records remain at `status=triage_failed` before closing the
  incident.
- **What was observed vs. unmeasured:** During the 2026-12-09 rehearsal
  (`lab.faults on llm-overloaded`, 2.5 minutes, level 1, normal traffic),
  **8 of ~4,046 complaints** reached `status=triage_failed` (verified in
  Redis). The oldest stuck complaint's remaining distance to `due_at` was
  not recorded in that run, and the requeue sweep above has not yet been
  rehearsed live on the lab (written against `lab/gateway.py` and
  `lab/triage.py`, still to be verified in a follow-up lab run).

## Re-evaluation or retraining trigger

None — availability, not data. Worth revisiting only if it recurs often
enough that level-3 keyword rules (62.7% right) run a meaningful share of
the month; then consider a second provider or investing in the rules
themselves.

## Degradation

Level 3 as soon as confirmed and expected to last past a few minutes — level
2 still calls the same LLM and would keep failing. Primary on-call decides
alone (group review required past 4 hours, 12-hour hard cap per
`docs/degradation.md`). Per `docs/on-call-charter.md`, spending >20% of the
30-day `triaged-in-time` error budget — or any missed PSD2 deadline —
triggers a post-mortem regardless (how long `llm-overloaded` takes to spend
20% of the 30-day budget was not measured in the 2.5-minute 2026-12-09 run
and remains explicitly unmeasured). Hold level 3 until the provider is
confirmed healthy, then return to level 1.

## Last rehearsed

2026-12-09, `lab.faults on llm-overloaded`, 2.5 minutes, normal traffic:
`triaged-in-time` drifted 99.89% → 98.9%; `valid-triage`/`reached-a-team`
did not move (see Detection); 8 complaints stuck at `triage_failed`.
