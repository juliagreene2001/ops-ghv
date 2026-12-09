# Service level objectives

*One section per headline service level indicator (SLI), four in all, one per
family. The lab starts with the lecture's four: keep each one or change it,
with a reason either way. `slo/slos.py` must say the same thing.*

See [`docs/adr/0001-slo-objectives.md`](adr/0001-slo-objectives.md) for the
options we considered and why.

## Traffic measured on our lab

*How many complaints, LLM attempts and deadlines per second, measured on
which date, over how long. Every budget below is computed from these.*

[measure on lab: Docker wasn't available for this session. Plan: bring the
stack up (`docker compose up -d --build`), let `world` run at its default
rate for at least 15–20 minutes (long enough for deadlines to start
occurring), then read `rate(http_requests_total{service="gateway",
route="/complaints"}[15m])`, `rate(triage_attempts_total[15m])` and
`rate(complaint_deadlines_total{psd2="yes"}[15m])` on Prometheus, with the
date and how long we measured.]

## Infrastructure: is it up and fast?

- **SLI (good events / total events):** complaints routed to a queue within
  60 s of arriving, over complaints that started at the gateway
  (`triaged-in-time` in `slo/slos.py`).
- **Where it is counted:** at the gateway, where a complaint **starts**
  (`http_requests_total{service="gateway",route="/complaints"}`), not where
  it ends — a complaint stuck before triage never finishes and would never
  count if counted at the end.
- **Objective and window:** 99%, standard multi-window burn-rate alerting
  (`slo/build.py`'s generated fast/slow windows).
- **Kept or changed, and why:** kept. An async workload's infrastructure
  question is "does a complaint get to someone," which this measures
  directly, and 99% is a defensible starting point for a workload with a
  15-business-day deadline (60 s of routing delay is negligible against
  that). We have not yet measured whether our own traffic already breaches
  or comfortably clears this, which is the test of the decision (see the
  ADR's "to watch").

## Input validity: is what reaches and leaves the model in the expected shape?

- **SLI (good events / total events):** LLM triage attempts that return a
  complete, valid answer, over all triage attempts (`valid-triage`).
- **Where it is counted:** per LLM **attempt**, not per complaint — triage
  retries on an invalid answer, so a complaint rarely fails outright, but
  every bad attempt is paid for in latency and cost and is an early sign of
  trouble before it reaches the complaint itself.
- **Objective and window:** 99%, standard multi-window burn-rate alerting.
- **Kept or changed, and why:** kept. Counting at the attempt level rather
  than the complaint level is the right granularity: it catches the
  `llm-malformed` and `triage-v2`-style problems (4% broken JSON, a
  vocabulary mismatch) before they compound into a complaint actually being
  misrouted, which is exactly the "known at once, before the customer sees
  it" signal this family is for.

## Output quality: is what comes out still right?

- **SLI (good events / total events):** triaged complaints whose product
  leads to a team, not left unassigned, over all triage outcomes
  (`reached-a-team`).
- **Where it is counted:** at the moment triage finishes, against the
  prompt's own list of products — this can disagree with the routing table,
  which belongs to a different team, and that disagreement is exactly what
  `triage-v2.md`'s runbook is about.
- **Known at once, or later? And what the other kind of signal would
  catch:** known at once. The other signal is `routed-right` (a secondary
  SLI, kept as-is): a complaint can reach a team and still be wrong, which
  only surfaces **later** (half a day to two days) when that team sends it
  back as not theirs. We keep both rather than merging them: `reached-a-team`
  catches "triage broke" immediately; `routed-right` catches "triage picked
  the wrong team" only once a human notices, which is slower but is the only
  way to catch a wrong-but-plausible answer.
- **Objective and window:** 99.9%, standard multi-window burn-rate alerting.
- **Kept or changed, and why:** kept, with the known-at-once/known-later
  pairing above made explicit — this is the one place the lecture's shipped
  set already had the two-signal structure the spec asks for, so changing it
  would remove information rather than add it.

## Business outcome: is the business getting what the AI is for?

- **SLI (good events / total events):** payment-product complaints answered
  within 15 business days (PSD2 Article 101), over all payment-product
  complaints with a deadline, counted at each deadline
  (`answered-in-time`).
- **Where it is counted:** at the moment each complaint's deadline arrives
  (`complaint_deadlines_total{psd2="yes"}`), not when it's answered — a
  complaint answered early doesn't change this SLI's shape, only whether it
  counted as met or breached when its own deadline came due.
- **Objective and window:** 96%, 30-day window.
- **Kept or changed, and why:** kept, provisionally. This is the only SLI
  tied directly to a legal deadline rather than an internal target, which is
  why we're treating "the lecture did it this way" as insufficient on its
  own and want to check it against measured traffic first: `slo/slos.py`'s
  own comment notes normal operation measured at 0.98% breaches on
  2026-11-09, i.e. a normal month already spends about a quarter of this
  budget. 96% is also specifically PSD2's own allowance for using a holding
  reply (up to 35 days) in exceptional cases, not an arbitrary number — so
  changing it would mean deciding how often we expect to need that legal
  exception, which we are not yet ready to commit to without our own dated
  measurement.

## One error budget, in events per 30 days

*Pick one SLO and show the arithmetic: events in 30 days, times one minus the
objective.*

[measure on lab: Docker wasn't available for this session. Once we have the
payment-product deadline rate from "Traffic measured on our lab" above, the
arithmetic for `answered-in-time` (objective 0.96) is:

```
events in 30 days = (deadlines/second) × 86,400 × 30
error budget      = events in 30 days × (1 − 0.96)
```

with the measured rate substituted in and the date it was measured noted
alongside the result.]

## What pages, and what opens a ticket

*For each SLO: the burn rates and windows that wake someone, and those that
only open a ticket.*

See `docs/on-call-charter.md`'s "What pages whom, and what opens a ticket"
table for the full list. In short: all four headline SLIs page on a fast
burn-rate window **except** `answered-in-time`, which only opens a ticket —
by design (`slo/slos.py`'s comment), since a missed deadline is 15 business
days downstream of its cause, and by the time it fires the cause has
already been paging for a while; paging again on the lagging symptom would
wake a second person about something already being handled.
