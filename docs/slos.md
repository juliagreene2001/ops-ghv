# Service level objectives

*One section per headline service level indicator (SLI), four in all, one per
family. The lab starts with the lecture's four: keep each one or change it,
with a reason either way. `slo/slos.py` must say the same thing.*

See [`docs/adr/0001-slo-objectives.md`](adr/0001-slo-objectives.md) for the
options considered and why.

## Traffic measured on our lab

*How many complaints, LLM attempts and deadlines per second, measured on
which date, over how long. Every budget below is computed from these.*

Measured 2026-12-09, `docker compose up -d --build`, `world` at its default
rate, 20 minutes of normal operation (no fault switches on), read on
Prometheus:

| Series | Rate |
|---|---|
| Complaints arriving (`http_requests_total{service="gateway",route="/complaints"}`) | 2.05 / s |
| Triage attempts (`triage_attempts_total`) | 2.06 / s |
| Payment-product deadlines reached (`complaint_deadlines_total{psd2="yes"}`) | 0.361 / s |

And, for context on the four headline SLIs themselves: `triaged-in-time`
99.89% (vs. 99% objective), `valid-triage` 100% (no invalid attempts in this
window), `reached-a-team` 100% (no `unassigned` outcomes), `answered-in-time`
99.69% met (0.313% breached, vs. 96% objective / 4% allowed) — all
comfortably inside objective with no fault switches on, as expected.

## Infrastructure: is it up and fast?

- **SLI (good events / total events):** complaints routed to a queue within
  60 s, over complaints that started at the gateway (`triaged-in-time`).
- **Where it is counted:** at the gateway, where a complaint starts — not
  where it ends, or a stuck complaint would never count.
- **Objective and window:** 99% over a rolling 30-day objective window.
  Separately, burn-rate alerts evaluate shorter paired windows (`14.4x`
  page over `1h`/`5m`, `6x` page over `6h`/`30m`, `1x` ticket over `3d`/`6h`).
- **Kept or changed, and why:** kept. 60 s of routing delay is negligible
  against a 15-business-day deadline. Measured 99.89% on our own lab
  (2026-12-09, normal traffic) — close to the 99% objective, so not loose
  enough to ignore; worth re-checking under load before trusting it has
  margin.

## Input validity: is what reaches and leaves the model in the expected shape?

- **SLI (good events / total events):** LLM triage attempts returning a
  complete, valid answer, over all attempts (`valid-triage`).
- **Where it is counted:** per attempt, not per complaint — triage retries,
  so a bad attempt rarely fails a complaint outright, but is an early sign of
  trouble before it compounds.
- **Objective and window:** 99% over a rolling 30-day objective window.
  Separately, burn-rate alerts evaluate shorter paired windows (`14.4x`
  page over `1h`/`5m`, `6x` page over `6h`/`30m`, `1x` ticket over `3d`/`6h`).
- **Kept or changed, and why:** kept. Counting at attempt level catches
  malformed or truncated LLM output such as `llm-malformed` before retries
  exhaust or a complaint is misrouted — the "known at once" validity signal
  this family is for. (It does not catch `triage-v2`: `read_with_llm()`
  validates against whichever prompt vocabulary is active, so the 2023
  product names pass validation cleanly and are caught downstream by
  `reached-a-team`.) Measured 100% on our lab (2026-12-09, 20 minutes,
  level 1, no fault switches on), as expected for normal operation.

## Output quality: is what comes out still right?

- **SLI (good events / total events):** triaged complaints whose product
  leads to a team, not left unassigned (`reached-a-team`).
- **Where it is counted:** from the triage routing outcome
  (`triage_outcomes_total`, comparing `outcome="unassigned"` against
  `routed|unassigned|rules`), recorded after `lab/triage.py` looks the
  validated product up in `ROUTING`. Because `read_with_llm()` validates
  against the prompt's own product list rather than `ROUTING`, this routing
  lookup is what detects a prompt/routing-table vocabulary mismatch such as
  `triage-v2` (`docs/runbooks/triage-v2.md`).
- **Known at once, or later?** Known at once. `routed-right` (secondary,
  unchanged) is the known-later signal: a complaint can reach a team and
  still be wrong, surfacing only when that team sends it back. We keep both:
  one catches "triage broke" immediately, the other "triage picked wrong"
  once a human notices.
- **Objective and window:** 99.9% over a rolling 30-day objective window.
  Separately, burn-rate alerts evaluate shorter paired windows (`14.4x`
  page over `1h`/`5m`, `6x` page over `6h`/`30m`, `1x` ticket over `3d`/`6h`).
- **Kept or changed, and why:** kept — the shipped set already has the
  two-signal structure the spec asks for. Measured 100% on our lab
  (2026-12-09, no fault switches on); the real test of this SLI is under
  `triage-v2`, not normal operation.

## Business outcome: is the business getting what the AI is for?

- **SLI (good events / total events):** payment-product complaints answered
  within 15 business days (PSD2 Art. 101), over all with a deadline
  (`answered-in-time`).
- **Where it is counted:** at each deadline, not at answer time — early
  answers don't change the SLI, only whether that deadline was met.
- **Objective and window:** 96% over a rolling 30-day objective window.
  Separately, alerting is ticket-only (`1x` burn rate over `3d`/`6h`;
  `pages: False` in `slo/slos.py`).
- **Kept or changed, and why:** kept, provisionally, as our group's own
  operational target. PSD2 Article 101 sets the 15-business-day response
  deadline for payment-service complaints (with an exceptional extension up
  to 35 business days when a holding reply is sent), but it does **not**
  prescribe a 96% target or a 4% breach allowance — the 96% objective is our
  internal operational error budget, not a legal quota. We keep 96% for now
  based on observed baseline headroom: we measured a 0.313% breach rate on
  2026-12-09 (20 minutes, level 1, no fault switches), compared with the
  0.98% reference in `slo/slos.py` (2026-11-09). Both sit comfortably inside
  a 4% operational budget, so we are holding 96% provisionally rather than
  tightening it until we have a longer measured window to decide from.

## One error budget, in events per 30 days

*Pick one SLO and show the arithmetic: events in 30 days, times one minus the
objective.*

For `answered-in-time` (objective 0.96), projecting from the 0.361
deadlines/s measured above (2026-12-09, 20 minutes, level 1, no fault
switches):

```
events in 30 days = 0.361 × 86,400 × 30  = 935,712
error budget      = 935,712 × (1 − 0.96) = 37,428.48 ≈ 37,428 breaches / 30 days
```

This projection assumes the sampled traffic rate (0.361 payment-product
deadlines/s) holds steady for the full 30 days. Measured 2026-12-09 (20
minutes, level 1, no fault switches), the current breach rate (0.313%)
spends a small fraction of this budget; `slo/slos.py`'s own comment notes
0.98% measured on 2026-11-09 (about a quarter of budget) as a separate
reference point — worth rerunning this measurement over a longer window
before concluding which is more representative of normal operation.

## What pages, and what opens a ticket

*For each SLO: the burn rates and windows that wake someone, and those that
only open a ticket.*

Full table in `docs/on-call-charter.md`. In short: all four headline SLIs
page on a fast burn-rate window except `answered-in-time`, which only opens
a ticket — it's a lagging signal, 15 business days downstream of its cause,
which has already been paging by the time it fires.
