# 0001: Keep the lecture's four headline SLIs, one per family

- **Status:** proposed
- **Date:** 2026-12-09
- **Author:** Julia Greene
- **Lesson:** L01

## Context

`slo/slos.py` ships four headline SLIs, one per family, and five secondary
ones. We have to decide, for each headline SLI, whether to keep it or change
the indicator, objective or window. At the first draft, we hadn't yet
measured our own traffic (Docker wasn't up that session), so the initial
proposal concerned **indicators and objectives**, not measured error budgets.
The dated evidence update below records the runs completed since then.

As shipped: `triaged-in-time` (infra, 60 s, 0.99), `valid-triage` (input
validity, 0.99), `reached-a-team` (output quality, known at once, 0.999),
`answered-in-time` (business outcome, PSD2 15-day deadline, 0.96).

## Options considered

These were the options and evidence available at the first draft.

| Option | For | Against |
|---|---|---|
| Keep all four as shipped | One question per family; `answered-in-time` is tied to a real legal deadline (PSD2 Art. 101) | Not yet checked against our own traffic |
| Tighten `reached-a-team` to 0.9999 | Unassigned complaints pile up at a capacity-limited dispatch desk | No measurement yet to back a tighter number |
| Promote `routed-right` to a second output-quality headline | Catches wrong-but-plausible routing that `reached-a-team` misses | Breaks the spec's one-SLI-per-family structure |

## Criteria

- Ties to something Norvane Finance or the regulator cares about, not just
  what's easy to measure.
- Distinguishes "known at once" from "known later" for output quality.
- Computable from what the lab already emits.

## Decision

Our initial proposal was to keep all four headline SLIs and objectives as
shipped, pending a first measured traffic run. For output quality, keep
`reached-a-team` (known at once) as headline and `routed-right` (known later, when a team sends a
complaint back) as the secondary that catches what it misses — state this
pairing explicitly in `docs/slos.md`.

## Consequences

- **Easier:** comparable with other groups; the PSD2 tie and the
  known-at-once/known-later pairing are the actual reasons, not "the lecture
  did it this way".
- **Harder:** the measured baselines are short, so they do not establish
  sustained performance against these objectives. If a longer normal run
  shows one already missed, this needs a follow-up ADR.
- **To watch:** the dated traffic measurements (`docs/slos.md`) and fault
  rehearsals test this proposal. Rehearsing `llm-overloaded` (2026-12-09,
  `docs/runbooks/llm-overloaded.md`) found a real gap: neither
  `valid-triage` nor `reached-a-team` moves when the LLM is unreachable —
  `reached-a-team`'s denominator excludes the `failed` outcomes
  this fault produces, and `valid-triage` never records a failed call as
  an attempt at all. Only `triaged-in-time` catches it, and slowly. Worth a
  follow-up ADR on whether to add an SLI that counts `triage_failed`
  directly, rather than relying on `triaged-in-time`'s indirect drift.

## Evidence update — 2026-12-10

The first traffic measurements have now been made. [Our SLO document](../slos.md)
records Julia's 2026-12-09 baseline (20 minutes, level 1, no faults) and
Ali's 2026-12-10 baseline (five-minute rate queries after about 25 minutes
of continuous operation, level 1, no faults). They are separate observations;
their traffic rates and projected error budgets must not be mixed. Neither
is a measurement of a full 30-day operating period.

Ali's [2026-12-10 triage-v2 rehearsal](../runbooks/triage-v2.md) adds evidence
for keeping immediate and delayed signals: new routing and its fast-page
alert recovered before the dispatch backlog cleared, while
`answered-in-time` later fell to an observed 82.88% over five minutes.
That is incident evidence, not the normal baseline or a 30-day result.

The [2026-12-10 overload recovery evidence](../runbooks/evidence/2026-12-10-llm-overloaded.md)
also follows 13 captured failed complaints through to answers: three within
their original deadlines and ten late, with receipt and deadline timestamps
preserved. Recovery completes that captured work; it does not undo missed
deadlines or establish the platform-wide SLI from this selected cohort.

This update removes the lack of a first measurement as an open item. It
does not accept or change the objectives: the record remains **proposed**
for group review, with longer-term performance and the provider-failure
monitoring gap still to consider.
