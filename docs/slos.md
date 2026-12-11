# Service level objectives

The four headline service level indicators (SLIs) are defined in `slo/slos.py`, one per family.

Decision history and alternatives: [ADR 0001](adr/0001-slo-objectives.md).

## Traffic measured on our lab

### Ali's baseline measurement

- Measurement date and time: 2026-12-10, 10:34 CET (Europe/Paris).
- Operating conditions: degradation level 1, all six fault switches OFF,  laptop and lab running continuously without sleep for approximately 25 minutes before measurement.


| Measurement | Events per second |
| --- | ---: |
| Incoming complaints | 2.0610239356743585 |
| Recorded triage attempts | 2.061009962678093 |
| Payment-product deadlines reached | 1.0338877909716173 |

Prometheus queries:

- Incoming complaints: `sum(rate(http_requests_total{service="gateway",route="/complaints"}[5m]))`
- Recorded triage attempts: `sum(rate(triage_attempts_total[5m]))`
- Payment-product deadlines reached: `sum(rate(complaint_deadlines_total{psd2="yes"}[5m]))`

Each result is an average rate per second over its five-minute window.
The deadline rate includes both met and breached payment-product deadlines.

The earlier dashboard percentages cited below were recorded separately
from this traffic sample. Their exact observation times and windows were
not all preserved; they are contextual observations, not proof of sustained
performance or the source of the event-budget calculation.

## Infrastructure: is it up and fast?

- **SLI (good events / total events):** `triaged-in-time`.
  Complaints routed to a queue within 60 seconds of receipt,
  divided by incoming complaints measured at the gateway.

- **Where it is counted:** The numerator uses
  `complaint_triage_seconds_bucket{le="60.0"}`, recorded in
  `lab/triage.py` when routing finishes. It includes queue waiting
  and processing time. The denominator uses
  `http_requests_total{service="gateway",route="/complaints"}`,
  recorded by the gateway's HTTP instrumentation in `lab/common.py`.
  The existing denominator includes all response status codes.
  The lab calculates the indicator using rates over the selected window.

- **Objective and window:** At least 99% within 60 seconds,
  evaluated over a rolling 30-day window.

- **Kept or changed, and why:** We kept 99% as our initial target. On 10 December 2026, Ali saw two dashboard readings above it, 99.72% and 99.85%. These observations do not prove 30-day performance. We will reassess the target using evidence from sustained operation and fault recovery.
- Measuring from receipt includes time spent waiting in the queue.
- Using arrivals as the denominator exposes work that never finishes.
- A 60-second threshold provides an early indication of processing delays.

Routing quickly does not guarantee routing correctly.

## Input validity: is what reaches and leaves the model in the expected shape?

- **SLI (good events / total events):** `valid-triage`.
  Recorded LLM triage attempts that pass JSON parsing and the
  application's validation checks, divided by all recorded valid
  and invalid triage attempts. Validation retries count separately.

- **Where it is counted:** In `lab/triage.py`, inside
  `read_with_llm()`. The counter `triage_attempts_total` is
  incremented with `result="valid"` when validation passes and
  `result="invalid"` when parsing or validation fails.

- **Objective and window:** At least 99% valid recorded attempts
  over a rolling 30-day window.

- **Kept or changed, and why:** We kept the 99% target. Ali's earlier dashboard showed 100% validity during baseline operation. We measure attempts so malformed responses are visible even when retries eventually succeed.

Provider connection failures are not counted as invalid responses by this counter.

The validator accepted the new category names, but the routing table still used the old names. That’s why `valid-triage` stayed at 100% while `reached-a-team` fell to 74.39%. [Triage rehearsal, 10 December, around 13:15 CET](runbooks/triage-v2.md)

## Output quality: is what comes out still right?

- **SLI (good events / total events):** `reached-a-team`.
  Good events are triage outcomes labelled `routed` or `rules`.
  Total eligible events are outcomes labelled `routed`, `rules`,
  or `unassigned`.

  SLI = (routed + rules) / (routed + rules + unassigned)

  The existing indicator excludes `failed` and `dispatch` outcomes.
  It measures whether routing found a recognized team, not whether
  that team was correct.

- **Where it is counted:** The counter `triage_outcomes_total`,
  recorded in `lab/triage.py` when a complaint is routed.

- **Known at once, or later? And what the other kind of signal
  would catch:** This indicator is known immediately at routing.
  It detects product names that do not map to a team.

  It misses complaints assigned to a recognized but incorrect team.
  The secondary indicator `routed-right` uses delayed feedback:
  `routing_sent_back_total` in `lab/world.py` counts complaints
  that simulated receiving teams reject as belonging elsewhere.

- **Objective and window:** At least 99.9% of eligible outcomes
  reach a recognized team over a rolling 30-day window.
  The existing secondary `routed-right` objective is 98% over
  a rolling 30-day window.

- **Kept or changed, and why:** We kept the current routing target.
- A product that cannot map to a team creates work requiring recovery.
- Immediate monitoring can detect a mismatch between the model’s vocabulary and the routing table.
- Delayed feedback is still necessary because a recognized team can be the wrong team.
- Ali's earlier baseline showed 100% reaching a team, which supports trying a strict initial target. 99.9% means at most one unassigned outcome per 1,000 eligible outcomes within that target.
- We initially retain the secondary 98% target to limit the extra work created by incorrect assignments. Ali observed approximately 98.83% at baseline on 10 December 2026. We will reassess it after measuring the effects of failures and recovery.

## Business outcome: is the business getting what the AI is for?

- **SLI (good events / total events):** `answered-in-time`.
  Payment-product complaints answered by their deadline, divided by
  all payment-product complaints whose deadline has been reached.

  SLI = met payment-product deadlines /
        (met + breached payment-product deadlines)

  Only events labelled `psd2="yes"` are included. Counting deadlines
  rather than completed answers ensures that unanswered complaints
  are represented when their deadlines are processed.

- **Where it is counted:** The counter `complaint_deadlines_total`
  in `lab/world.py`, inside the deadline-checking loop.
  Good events have `result="met"` and `psd2="yes"`.
  Total events include both `met` and `breached` results with
  `psd2="yes"`.

- **Objective and window:** At least 96% of eligible complaints
  answered by their deadline, evaluated over a rolling 30-day window.
  The lab models 15 business days as 15 real minutes. The 96% is our
  internal service target. Each eligible complaint still has its own deadline.

  For payment-service complaints covered by PSD2, the usual reply deadline
  is 15 business days from receipt. If exceptional circumstances beyond the
  provider's control prevent a final answer by then, the provider must send
  an interim reply explaining the delay and giving the final deadline.
  The customer must receive the final reply within 35 business days of the
  original receipt. [PSD2 Article 101(2)](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32015L2366#page=74)

- **Kept or changed, and why:** We propose keeping this indicator
  because it measures the customer outcome: receiving an answer
  on time. Fast processing, valid model responses and successful
  routing do not guarantee that this outcome is achieved.

  On 10 December 2026, Ali observed a five-minute
  result of approximately 99.01%, which exceeded this target, but a short baseline
  does not establish sustained performance.

  This target provides a 4% operational error budget. It is more
  tolerant than a 98% target, which would halve that budget.

  We ran the test. Of the 13 complaints we followed, 3 were answered on time
  and 10 were late. We’re keeping our 96% target for now.
  [Provider-overload rehearsal results](runbooks/evidence/2026-12-10-llm-overloaded.md)

  This SLO is delayed: results appear when deadlines are reached.
  Earlier infrastructure and quality indicators are therefore
  needed to detect problems before customer deadlines are missed.

### Would a 12-minute checkpoint give us time to intervene?

We checked all L01 complaints received from 11:00 up to 12:00 CET on
11 December 2026. Of 7,071 receipts, 3,758 had a payment product in the
simulator's ground truth (cards, accounts or payments). At 12:25 CET every
case had passed both checkpoints. For each eligible receipt we compared
`answered_at - received_at` with 720 and 900 seconds, keeping every eligible
receipt in the denominator, including cases still open at each checkpoint.

| Time since receipt | Answered by then | Still open then |
| --- | ---: | ---: |
| 12 minutes | 3,697 / 3,758 (98.38%) | 61 |
| 15 minutes | 3,702 / 3,758 (98.51%) | 56 |

Five of the 61 still open at minute 12 received an answer within the next
three minutes. The other 56 were answered after minute 15. This makes minute
12 worth testing as an internal follow-up point. This one-hour sample
measures existing performance. The effect of intervening at minute 12
still needs to be tested. We keep the 15-minute deadline and its existing
30-day SLO.

## One error budget, in events per 30 days

Our main estimate for the 30-day `answered-in-time` error budget is
**107,193 missed deadlines**. We use Ali’s 10 December sample because the
lab had run continuously for about 25 minutes and we know the five-minute
measurement window. At the observed rate, 1.0338877909716173 eligible
deadlines per second × 86,400 seconds × 30 days gives about 2,679,837
eligible deadlines. Our 96% target leaves a 4% budget, or about 107,193.

For comparison, Julia observed 0.361 eligible deadlines per second. At
that rate, the same 4% gives **37,428**. Incoming traffic was similar in
both samples, but fewer payment complaints reached their deadlines each
second in Julia’s sample. Deadlines are counted 15 lab minutes after
receipt, so the shorter warm-up may have contributed. [Julia’s baseline](#julias-separate-baseline-and-budget-observation)

Each estimate assumes its sampled rate continues for 30 days. To find
how many deadlines were actually missed, count the `complaint_deadlines_total`
events labelled `psd2="yes"` and `result="breached"` over that period.
Each complaint still has its own deadline.

## What pages, and what opens a ticket

Burn rate is the observed bad-event fraction divided by
(1 - the SLO objective).

We retain the following multiwindow alert rules:

- Fast page: burn rate strictly above 14.4 in both the
  one-hour and five-minute windows.
- Slower page: burn rate strictly above 6 in both the
  six-hour and thirty-minute windows.
- Ticket: burn rate strictly above 1 in both the
  three-day and six-hour windows.

Both windows must satisfy the condition for the same SLO.
The longer window establishes sustained impact; the shorter
window checks that the problem is still active.

| SLO | Page rules | Ticket rule |
| --- | --- | --- |
| triaged-in-time | Both | Yes |
| valid-triage | Both | Yes |
| reached-a-team | Both | Yes |
| answered-in-time | None | Yes |
| routed-right | Both | Yes |
| gateway-available | Both | Yes |
| drafts-fast | Both | Yes |
| report-on-time | Both | Yes |
| desk-queue-short | Both | Yes |

answered-in-time has ticket alerts only because deadline
outcomes lag their causes. Earlier infrastructure and quality
alerts provide the urgent signals.

A page calls for immediate on-call attention. A ticket calls
for tracked investigation. These rules classify Prometheus
alerts; notification delivery and ticket creation require
separate integrations.

## Julia's separate baseline and budget observation

Measured 2026-12-09 after 20 minutes of normal operation at the default
world rate, with no fault switches on. The original observation did not
record an exact clock time or PromQL averaging window.

| Series | Rate |
|---|---|
| Incoming complaints | 2.05 / s |
| Triage attempts | 2.06 / s |
| Payment-product deadlines reached | 0.361 / s |

Julia's headline readings were triaged-in-time 99.89%, valid-triage 100%,
reached-a-team 100%, and answered-in-time 99.69% (reported breach rate
0.313%, with rounding). These are her dated observations, separate from
Ali's 2026-12-10 sample.

Using Julia's sampled eligible-deadline rate:

```text
Projected events = 0.361 × 86,400 × 30 = 935,712
Projected 4% budget = 935,712 × 0.04 = 37,428.48 events
```

We keep this calculation for comparison. We use [Ali’s projection](#one-error-budget-in-events-per-30-days)
for the group’s 30-day error budget.
