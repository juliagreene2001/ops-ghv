# 0001: Keep the lecture's four headline SLIs, one per family

- **Status:** proposed
- **Date:** 2026-12-09
- **Author:** Julia Greene
- **Lesson:** L01

## Context

`slo/slos.py` ships four headline SLIs, one per family, and five secondary
ones. We have to decide, for each headline SLI, whether to keep it or change
the indicator, objective or window — and we haven't yet measured our own
traffic (Docker wasn't up this session), so this is about which
**indicators and objectives** to use, not their error budgets.

As shipped: `triaged-in-time` (infra, 60 s, 0.99), `valid-triage` (input
validity, 0.99), `reached-a-team` (output quality, known at once, 0.999),
`answered-in-time` (business outcome, PSD2 15-day deadline, 0.96).

## Options considered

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

Keep all four headline SLIs and objectives as shipped, pending a first
measured traffic run. For output quality, keep `reached-a-team` (known at
once) as headline and `routed-right` (known later, when a team sends a
complaint back) as the secondary that catches what it misses — state this
pairing explicitly in `docs/slos.md`.

## Consequences

- **Easier:** comparable with other groups; the PSD2 tie and the
  known-at-once/known-later pairing are the actual reasons, not "the lecture
  did it this way".
- **Harder:** committing to objectives untested against our own traffic — if
  a measured run shows one already missed in normal operation, this needs a
  follow-up ADR.
- **To watch:** the first dated traffic measurement (`docs/slos.md`) is the
  test of this decision. Rehearsing `llm-overloaded` (2026-12-09,
  `docs/runbooks/llm-overloaded.md`) found a real gap: neither
  `valid-triage` nor `reached-a-team` moves when the LLM is unreachable —
  `reached-a-team`'s denominator excludes the `dispatch`/`failed` outcomes
  this failure produces, and `valid-triage` never records a failed call as
  an attempt at all. Only `triaged-in-time` catches it, and slowly. Worth a
  follow-up ADR on whether to add an SLI that counts `triage_failed`
  directly, rather than relying on `triaged-in-time`'s indirect drift.
