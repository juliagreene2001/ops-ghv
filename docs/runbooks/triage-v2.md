# Runbook: Triage vocabulary incompatible with routing

## Detection

Watch the output-quality SLO `reached-a-team`. Use this query to check its fast-page alert.

```promql
ALERTS{alertname="SLOBurn14_4x",slo="reached-a-team",alertstate="firing"}
```

It fires when the burn rate exceeds 14.4 in both the one-hour
and five-minute windows.

In my 2026-12-10 rehearsal, the fault started at 13:07:47 CET.
I saw the alert firing around 13:15. I didn't record exactly when it first fired.

Supporting symptoms:
- `reached-a-team` falls and unassigned outcomes increase.
- The dispatch queue grows.
- `valid-triage` can remain at 100% because the new category names
  pass validation even though the routing table cannot handle them.

## First check

Check the active fault switches and degradation level:

```bash
docker compose exec gateway python -m lab.faults list
```

Check whether the prompt vocabulary changed without a corresponding
routing-table update.

In `lab/triage.py`, `read_with_llm()` selects the prompt and validation
vocabulary together. Routing then independently looks up the returned
product in `ROUTING`, defined in `lab/data.py`.

For example, the v2 vocabulary accepts "Credit card", while the routing
table expects "Credit card or prepaid card". The answer passes validation
but is routed to `unassigned`.

Check the five-minute unassigned outcome rate:

```promql
sum(rate(triage_outcomes_total{outcome="unassigned"}[5m]))
```

Compare its rise with the release time and dispatch queue growth.
An empty result must not be interpreted as confirmed zero without
checking that telemetry is healthy.

## Rollback

Restore the compatible prompt:

```bash
docker compose exec gateway python -m lab.faults off triage-v2
```

Record the rollback time and confirm the switch is OFF:

```bash
date "+%Y-%m-%d %H:%M:%S %Z"
docker compose exec gateway python -m lab.faults list
```

Verify recovery with current telemetry and continuing routing traffic:

1. Confirm Prometheus targets are healthy and routing is still processing
   complaints. Zero errors with no processing is not recovery.
2. Check that the five-minute unassigned rate returns to zero and
   `reached-a-team` recovers. Allow fault-period observations to leave
   the rolling window.
3. Confirm the selected fast-page query returns no firing series.
4. Follow `dispatch_queue_depth` until the accumulated backlog drains.
5. Continue checking answers and deadline outcomes: clearing the routing
   alert and emptying dispatch do not establish that all affected
   complaints have been answered.

During our rehearsal, routing and the fast page had recovered by the
13:25 observation, but 154 complaints still awaited dispatch.
The queue was first observed empty around 13:44.

## The work done wrong in between

Turning the fault OFF restores normal routing for new complaints.
Complaints already waiting at dispatch still need to be handled.
The simulated dispatch worker automatically assigns them to the appropriate team,
which then handles the answer.
They do not all go to the cards team, and we should not submit
duplicate complaints to restart the process.

The primary on-call follows affected complaints through to completion and
escalates unresolved cases to the secondary on-call. To check recovery,
watch the dispatch backlog and check `status`, `answered_at` and
`within_deadline` for each affected complaint ID.

An empty dispatch queue only means nobody is waiting at dispatch.
Some complaints may still be with a team. An answer received late
completes the work but does not undo the missed deadline.

In our rehearsal, the queue contained 154 complaints around 13:25
and was first observed empty around 13:44. We later inspected one
complaint that was answered by the cards team within its deadline.
We did not establish that this complaint belonged to the incident
or verify completion of every affected complaint.

For future rehearsals, record affected IDs and their outcomes
before the lab's complaint records expire after two hours.
A missing record must not be treated as proof of completion.

## Re-evaluation or retraining trigger

A change to the product vocabulary must trigger a compatibility
check across the prompt, validation rules and routing table.
A response can pass validation while its product name has no
matching destination.

Before enabling a new vocabulary again, test both the new names
and existing categories with complaints whose correct teams are
known. Check that they reach the correct team, not just any
recognised team. Also check delayed signals such as complaints
sent back by the receiving team.

If the vocabulary is compatible but classification still sends
complaints to the wrong teams, evaluate those failures using
labelled examples. The results should determine whether we need
better examples, revised prompts, different rules or a model change.
Retraining is not automatically the answer to a routing-table
mismatch.

## Degradation

During the incident, the model called a complaint **“Credit card,”** while the router expected **“Credit card or prepaid card.”** Because the names didn’t match, the complaint went to dispatch. Rolling back restores the category name the router recognizes, so new complaints can reach the cards team again.

Level 3 would switch routing to keyword rules. That would leave the naming mismatch in place for when level 1 returns, and those rules chose the right team only **62.7% of the time on the dataset**. That’s why we suggest explaining the rollback in those practical terms.

Stay at level 1 and roll back the prompt so its category names match the routing table again. Level 3 bypasses the mismatch and leaves it in place. Its keyword rules chose the correct team for only 62.7% of complaints in the lab dataset.

```bash
docker compose exec gateway python -m lab.faults off triage-v2
```

Level 2 changes drafts only, so it does not fix this routing
problem.

The primary on-call performs the rollback and checks recovery.
If rollback is unavailable or
routing does not recover, involve the secondary on-call and
investigate the prompt, validation vocabulary and routing
table. A permanent compatibility fix must go through review
before release.

This runbook does not authorize switching to a degraded level,
so no degraded operating period applies. Any separate emergency
fallback must follow the agreed authority and maximum duration
in docs/degradation.md.

Verify that normal routing continues, unassigned outcomes stop
increasing, and the routing alert clears. Continue following
the existing dispatch backlog and affected complaints through
to their answers. Restoring new routing does not complete work
already delayed or undo a missed deadline.

Our recorded rehearsal stayed at level 1 throughout.

## Last rehearsed

Date: 2026-12-10, Europe/Paris (CET).
Fault switch: triage-v2.
Degradation level: 1 throughout the rehearsal.
Other fault switches remained OFF.

Observations were recorded from Prometheus and Grafana screenshots.
Times without seconds are approximate observation times.

| Time (CET) | Observation |
|---|---|
| 13:07:47 | Enabled triage-v2. |
| Around 13:15 | Reached-a-team measured 74.39% over five minutes. Valid-triage remained 100%. SLOBurn14_4x for reached-a-team was observed firing. Exact first firing time was not recorded. |
| 13:18:51 | Disabled triage-v2. The CLI confirmed all faults OFF and degradation level 1. Actual fault duration: 11 minutes 4 seconds. |
| Around 13:25 | Reached-a-team recovered to 100%; the fast-page query returned no firing series. Dispatch queue: 154. Answered-in-time: 98.95%. |
| Around 13:37 | Reached-a-team remained 100% and the fast page remained cleared. Dispatch queue: 31. Answered-in-time fell to 82.88%, showing delayed deadline impact. |
| Around 13:44 | Dispatch queue first observed empty. Triaged-in-time: 99.81%; valid-triage: 100%; reached-a-team: 100%; answered-in-time: 96.17%. The fast-page query remained empty. |

All success percentages above use the five-minute window.
The lowest observed answered-in-time reading was 82.88%;
the minimum across the entire incident was not established.

Rollback restored new routing before the dispatch backlog cleared.
Customer deadline impact remained visible after the routing alert cleared.
An empty dispatch queue does not prove that every affected complaint
has been answered, and later processing cannot undo a missed deadline.
These observations do not establish attainment of the full 30-day SLO.

### Earlier rehearsal by Julia — 2026-12-09

Julia rehearsed `triage-v2` for 2.5 minutes at level 1 with normal traffic.
Her recorded `reached-a-team` result fell from 100% to 85.9%; unassigned
outcomes rose from zero to approximately 0.27/s. `routed-right` remained
at 98.3%. These are separate observations from Ali's 2026-12-10 run above.

At the lab's default clock, team pickup takes 30–120 real seconds, so
sendbacks can occur within a 150-second rehearsal. Unmapped vocabulary
produces unassigned complaints rather than a recognised but incorrect
team, which explains why reached-a-team is the immediate signal here.

The estimate of roughly 40 unassigned complaints comes from multiplying
0.27/s by 150 seconds; it is not an exact Redis count. Julia did not record
the exact unassigned count or the post-rollback sent-back counter delta.
The level-1 rollback procedure in this runbook supersedes the earlier
level-3 fallback proposal for this quality fault.
