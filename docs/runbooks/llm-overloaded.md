# Runbook: LLM provider overloaded or unreachable

## Detection

Rehearsed 2026-12-09 (`lab.faults on llm-overloaded`, 2.5 minutes, normal
traffic) — the result contradicts the obvious guess:

- `valid-triage` and `reached-a-team` **stayed at 100%**. A 529 raises an
  exception before `read_with_llm()` ever records an "invalid" attempt, and
  `reached-a-team`'s denominator (`outcome=~"routed|unassigned|rules"`)
  doesn't include the `failed` outcomes this fault produces — so neither
  headline SLI moved in this rehearsal.
- **`triaged-in-time` is the one that burns**, and slowly: 99.89% baseline
  → 98.9% after 2.5 minutes. A `triage_failed` complaint never calls
  `route()`, so it never reaches the 60 s histogram's numerator — it's not
  late, it's permanently absent, which only shows up as the ratio drifting
  down as more complaints accumulate that way.
- 8 of ~4,046 complaints ended up stuck at `status=triage_failed` in that
  observation (counted by inspecting Redis statuses). The failed-outcome
  counter measures new failures; it is not a gauge of outstanding failed
  complaints. Use the captured-record procedure below for that backlog.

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

For the injected lab fault, restore the provider's normal behavior:

```bash
docker compose exec gateway python -m lab.faults off llm-overloaded
```

If the provider remains unavailable, use level 3 for new work within the
authority and duration limits in [the degradation policy](../degradation.md):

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

Once the provider is confirmed healthy, return to level 1 and verify that
normal LLM routing continues. An empty error series without active traffic
and healthy telemetry is not recovery. Fault-period failures can remain
inside a five-minute rate after the fault is OFF.

Ali's 2026-12-10 rehearsal restored the provider by switching the fault OFF;
it stayed at level 1 throughout. That run did not test a transition to level 3.

## The work done wrong in between

Degrading to level 3 only protects **newly arriving** complaints. Complaints
that hit 529 during the outage remain at `status=triage_failed` in Redis,
unretried and outside every team queue, still aging toward their 15-day
deadline.

- **Owner:** Primary on-call engineer handling the incident (or secondary if
  escalated per `docs/on-call-charter.md`).
- **Capture:** For a planned rehearsal, save the failed-record baseline
  before injecting the fault. After rollback, capture a frozen list of
  newly observed failed IDs using [the manual recovery tool](../../scripts/README.md).
  Keep the manifest and status evidence outside the container before its
  complaint records expire. Do not silently replace the baseline with an
  empty one if it was not collected.
- **Action:** With the provider healthy, all lab faults OFF and level 1
  restored, preview the captured set, replay one identified complaint, and
  verify its progress before applying a bounded batch. The tool preserves
  receipt time, deadline and expiry; it checks the record and queue before
  enqueueing and skips any ID already marked as attempted. It is manual,
  restricted to the lab stub, and does not provide automatic retries or
  application-level exactly-once processing. Selection is by ID, not deadline.
- **During an ongoing outage:** The current tool does not replay at level
  3 or while any fault is active. The owner must track the captured IDs and
  original deadlines and escalate urgent unresolved work to the secondary.
  Level 3 protects new work; it does not recover these existing records.
- **Verify:** Follow every captured ID through to `status="answered"`
  with an `answered_at` value. Record `within_deadline`, and compare
  receipt/deadline timestamps with the manifest. Zero `triage_failed`, an
  empty queue or `status="routed"` alone does not establish completion.
  A missing/expired record is unresolved evidence. A failed replay needs
  investigation; do not remove its marker to force another attempt.
- **What was observed vs. unmeasured:** During the 2026-12-09 rehearsal
  (`lab.faults on llm-overloaded`, 2.5 minutes, level 1, normal traffic),
  **8 of ~4,046 complaints** reached `status=triage_failed` (verified in
  Redis). The oldest stuck complaint's remaining distance to `due_at` was
  not recorded, and completion of those eight records was not established.
  The earlier unguarded requeue sweep was not rehearsed and is replaced by
  the guarded procedure above.
- **Separate completed recovery, 2026-12-10:** Ali captured 13 newly
  observed failed complaints relative to a zero-failure baseline. At
  17:24:12 CET, all 13 had answers: three within their original deadlines
  and ten late, with original receipt/deadline timestamps unchanged. The
  final replay invocation skipped all 13 as `already_attempted`; it did
  not enqueue them again. See the [saved evidence](evidence/2026-12-10-llm-overloaded.md).

## Re-evaluation or retraining trigger

None — availability, not data. Worth revisiting only if it recurs often
enough that level-3 keyword rules (62.7% right) run a meaningful share of
the month; then consider a second provider or investing in the rules
themselves.

## Degradation

Use level 3 for a confirmed provider availability failure that cannot
promptly be rolled back; level 2 still calls the same LLM for triage.
Primary on-call decides within [the degradation policy](../degradation.md).
The initial lab limit is **2 real minutes**, with earlier intervention for
budget, queue, deadline or telemetry risk. It ends a planned drill's
exposure; during an unresolved outage it requires immediate secondary
review, not automatic restoration of the broken provider. Any continuation
follows the policy's group authorization and recorded next-review rule.

Watch new failed work, delayed sendbacks, desk growth and the original
deadlines of affected complaints. A green `reached-a-team` result under
rules does not prove correct routing, and the business outcome arrives
later. Follow the [read-only checks](../fallback-checks.md), and track
existing `triage_failed` IDs separately: switching levels does not recover
them. Return to level 1 only after provider health is verified.

Spending >20% of any SLO's budget, or a platform-caused missed legal
deadline, triggers a post-mortem under [the charter](../on-call-charter.md).
Twenty percent is not permission to continue the fallback. Time to consume
that share was not measured in the 2026-12-09 rehearsal and remains unknown.

## Last rehearsed

2026-12-09, `lab.faults on llm-overloaded`, 2.5 minutes, normal traffic:
`triaged-in-time` drifted 99.89% → 98.9%; `valid-triage`/`reached-a-team`
did not move (see Detection); 8 complaints stuck at `triage_failed`.

2026-12-10, Ali: `llm-overloaded` ON at 16:41:36 CET and OFF at 16:46:36
CET, level 1 throughout. Around 16:47, the five-minute failed-triage rate
was 2.45398 per minute. Recovery of the captured 13-record set was confirmed
at 17:24:12 CET (13 answered, three on time, ten late). Exact alert detection
latency and full fault-period four-SLI readings were not established from
the supplied evidence. The captured cohort is not the platform-wide SLI.
