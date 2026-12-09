# Runbook: LLM provider overloaded or unreachable

## Detection

*Which alert fires, on which SLO, after how long: measured on our lab.*

`valid-triage` (input validity) and `reached-a-team` (output quality) both
burn: every triage attempt against an unreachable provider raises an
exception in `lab/triage.py`'s `process()`, which is caught, written as
`status=triage_failed` on the complaint, and counted as
`triage_outcomes_total{outcome="failed"}` — not `invalid`, so it shows first
as triage attempts never completing rather than as a validation error.
[measure on lab: switch `llm-overloaded` on, time how long until the fast
burn-rate alert on `valid-triage` (or `reached-a-team`, since a failed
complaint never reaches a team either) fires, and record the date.]

## First check

Check whether this is us or the provider:

- `docker compose exec gateway python -m lab.faults list` — is
  `llm-overloaded` or `llm-slow` on (we did it to ourselves, in the lab) or
  is the real provider down (if `LLM_MODE=real`)?
- `docker compose logs llm` / `docker compose logs triage` for the exception
  `process()` caught (connection errors, 529 "overloaded" responses).
- Was anything just deployed to `triage` or to the prompt itself? If so,
  check `triage-v2.md` instead — a bad prompt can look like a provider
  failure if it causes the LLM to time out on malformed output, but the fix
  is different.

## Rollback

There is nothing of ours to roll back — the provider is external. The
action is to stop paying its cost and degrade instead:

```
docker compose exec gateway python -m lab.faults level 3
```

Verify: the dashboard's "Where triage sent complaints" panel should show
`rules` outcomes replacing `failed` ones, and `valid-triage` /
`reached-a-team` should stop burning (keyword rules don't call the LLM at
all). If we are testing the switch itself rather than a real outage, turn it
back off afterwards: `docker compose exec gateway python -m lab.faults off
llm-overloaded`.

## The work done wrong in between

Every complaint that hit the provider while it was down is left with
`status=triage_failed` in Redis (`lab/triage.py`) — it is not retried
automatically and does not appear on any team's queue, so it keeps aging
toward its 15-business-day deadline with nobody working it. Once degraded to
level 3 (or the provider recovers), these must be found and re-triaged by
hand: scan for complaints with `status=triage_failed` and either re-run them
through `process()` now that triage is healthy again, or route them straight
to the dispatch desk if their deadline is close. [measure on lab: count how
many complaints reached `triage_failed` during one timed run of
`llm-overloaded`, and how close to their deadline the oldest one was.]

## Re-evaluation or retraining trigger

This is a provider availability problem, not a data or vocabulary problem:
nothing here calls for retraining. The trigger to revisit is operational —
if `llm-overloaded` (or its real equivalent) recurs often enough that level-3
keyword rules are running a meaningful share of the month, that's a sign to
either pick a second LLM provider or to invest in making the keyword rules
(`lab/rules.py`, 62.7% right today) good enough to run as the normal fallback
rather than an emergency one.

## Degradation

Move to level 3 (triage by keyword rules) as soon as `llm-overloaded` is
confirmed and expected to last more than a few minutes — level 2 still
drafts with the same LLM and so would keep failing, and level 3 is the
lowest level that restores routing without a human reading every complaint.
The on-call engineer decides and can act alone (`docs/on-call-charter.md`);
staying above 20% of a day's error budget for more than [measure on lab] is
the trigger for a post-mortem regardless of how fast it was fixed. Hold
level 3 until the provider's health is confirmed restored (a few clean
minutes with the switch off, or, for the real provider, a status-page
update), then return to level 1.

## Last rehearsed

[measure on lab: run `docker compose exec gateway python -m lab.faults on
llm-overloaded`, watch the dashboard, write the date, how long it took the
alert to fire, and how many complaints went to `triage_failed` before we
degraded to level 3.]
