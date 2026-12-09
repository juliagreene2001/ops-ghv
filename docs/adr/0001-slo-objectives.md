# 0001: Keep the lecture's four headline SLIs, one per family

- **Status:** proposed
- **Date:** 2026-12-09
- **Author:** Julia Greene
- **Lesson:** L01

## Context

The lab ships with four headline service level indicators (SLIs), one per
family (infrastructure, input validity, output quality, business outcome),
and five secondary ones, defined in `slo/slos.py`. Before writing
`docs/slos.md` the group has to decide, for each headline SLI, whether to
keep it as the lecture set it or change the indicator, the objective or the
window.

We have not yet measured our own traffic on the lab (Docker wasn't up for
this session), so this record is about which **indicators and objectives**
to use, not yet their error budgets in events per 30 days — that arithmetic
lands in `docs/slos.md` once we have a dated measurement.

The four candidates, as shipped:

- `triaged-in-time` (infrastructure, async): complaints routed to a queue
  within 60 s, objective 0.99.
- `valid-triage` (input validity, async): LLM triage attempts returning a
  complete, valid answer, objective 0.99.
- `reached-a-team` (output quality, async, known at once): triaged
  complaints whose product leads to a team, not left unassigned, objective
  0.999.
- `answered-in-time` (business outcome, async): payment-product complaints
  answered within 15 business days (PSD2), objective 0.96.

## Options considered

| Option | For | Against |
|---|---|---|
| Keep all four as shipped | They already cover one question per family; the business-outcome one is tied directly to a legal deadline (PSD2 Article 101), which is the figure that matters most to Norvane Finance | Not yet checked against our own traffic; may be too strict or too loose once we have real numbers |
| Tighten `reached-a-team` to 0.999 → 0.9999 | "Unassigned" complaints skip routing entirely and pile up at the dispatch desk, which the lab shows has limited capacity | We have not measured how often this actually happens on our lab, so a tighter number would be a guess, not a decision |
| Replace `answered-in-time`'s window or objective | The lecture's 0.96 only covers payment products (PSD2); loan and debt-collection complaints keep the company's own 15-day promise but aren't an SLO at all | Dropping a legal deadline from "known at once" output-quality coverage risks losing track of the thing the regulator actually asks about |
| Add a second output-quality SLI now (e.g. `routed-right`, already shipped as a secondary) as a headline | Output quality is checked only "at once" by `reached-a-team`; a complaint can reach a team and still be wrong, which only shows up later when the team sends it back | The spec asks for one headline SLI per family; promoting a secondary one changes the shape of the four-family structure the lecture used for comparison across groups |

## Criteria

- **Ties to something Norvane Finance or the regulator actually cares about**
  (a missed PSD2 deadline, a complaint nobody ever saw) over indicators that
  are easy to measure but don't matter on their own.
- **Distinguishes "known at once" from "known later"** for output quality,
  since the lecture explicitly asks what the other kind of signal would
  catch.
- **Can be computed from what the lab already emits**, so the SLO can be
  verified by rerunning it, not just asserted.

## Decision

Keep all four headline SLIs and their objectives as shipped
(`triaged-in-time` 0.99, `valid-triage` 0.99, `reached-a-team` 0.999,
`answered-in-time` 0.96), pending a first measured traffic run. For output
quality, keep `reached-a-team` as the headline (known at once) and keep
`routed-right` as the secondary SLI that catches what it misses (known
later, when a team sends a complaint back) — write this pairing out
explicitly in `docs/slos.md` rather than leaving it implicit.

## Consequences

- **Easier:** the four SLIs stay directly comparable with every other
  group's, since the deadline is a dated figure we can defend ("the lecture
  did it this way" is not itself the reason — the reason is the PSD2 tie and
  the known-at-once/known-later pairing above).
- **Harder:** we are committing to objectives we have not yet checked
  against our own traffic. If the first measured run shows `reached-a-team`
  or `valid-triage` already miss their objective in normal operation, this
  record will need a follow-up ADR loosening them, or `docs/degradation.md`
  will need to say we expect to spend budget faster than planned.
- **To watch:** the first dated traffic measurement (`docs/slos.md`,
  "Traffic measured on our lab") is the test of this decision. If it
  contradicts an objective here, that is a reason to change it, which this
  ADR's own rule requires us to write down.
