# 0003: Exclude age, status/sex and foreign-worker fields from scoring, retain them for audit and measurement

- **Status:** accepted
- **Date:** 2026-12-10
- **Author:** Ali Vakof, Model Owner
- **Lesson:** L03

## Context

The baseline credit models directly use age, combined personal status/sex
and foreign-worker status. In the measured baseline, the GBM cited at least
one of them in 129/363 declines or referrals (35.5%); the scorecard did so
in 131/364 (36.0%). Suppressing those words in a letter would not remove
their influence on scoring. The combined status/sex field also cannot
reliably identify women and men separately.

We measured an exclusion experiment on 2026-12-10, 20:44:49–20:45:15 CET,
using the same 1,000-row file, package inventory, model recipes, 80/20 split,
five stratified folds, seed 7 and decision thresholds as the baseline. This
was offline fitting and evaluation, with no application stack or degradation
level active. [The comparison](../governance/sensitive-exclusion-comparison.md)
contains every group, complete card outputs, source patch, test results and
artifact hashes. The measured costs include both favorable and unfavorable
changes:

| Measure | GBM baseline → exclusion | Scorecard baseline → exclusion |
|---|---:|---:|
| Pooled five-fold OOF AUC | 0.787 → 0.796 (+0.009) | 0.782 → 0.776 (−0.006) |
| 200-row holdout AUC | 0.826 → 0.808 (−0.018) | 0.810 → 0.800 (−0.010) |
| Loaded-model approval, all rows | 63.7% → 64.8% | 63.6% → 64.2% |
| Declines/referrals citing excluded fields | 129/363 → 0/352 | 131/364 → 0/358 |
| Ages 18–24: OOF approval | 47.3% → 52.0% | 50.0% → 49.3% |
| Ages 18–24: bad among OOF approved | 22.5% → 24.4% | 25.3% → 28.4% |
| Ages 25–34: OOF approval | 62.2% → 61.5% | 60.2% → 60.7% |
| Ages 25–34: bad among OOF approved | 18.2% → 16.0% | 17.6% → 17.4% |
| Ages 35–49: OOF approval | 75.2% → 74.8% | 71.8% → 70.0% |
| Ages 35–49: bad among OOF approved | 12.9% → 12.6% | 11.8% → 11.7% |
| Ages 50+: OOF approval | 71.5% → 69.9% | 74.0% → 71.5% |
| Ages 50+: bad among OOF approved | 14.8% → 15.1% | 14.3% → 14.8% |
| Foreign-worker group: OOF approval (n=37) | 86.5% → 78.4% | 97.3% → 67.6% |

No confidence interval or significance test was computed. The all-row
decision/reason figures include 800 training rows; they differ from the OOF
evaluation. The small foreign-worker group has four bad outcomes and no
reported AUC. Historical collection, oversampling and combined coding remain
limitations of the [datasheet](../governance/datasheet.md). Removing direct
inputs does not establish fairness or remove proxies.

## Options considered

| Option | For | Against |
|---|---|---|
| Keep all inputs and monitor groups | Preserves the baseline and its measured scorecard AUC | Retains direct use of the three fields; monitoring alone does not meet the selected exclusion objective |
| Keep inputs but omit them from reasons | Prevents explicit sensitive-field wording | Leaves scoring influence intact and makes explanations less complete; not a scoring mitigation |
| Constrain their use in the model | Could encode a narrower policy | Requires a separately specified constraint and evaluation; no such variant or cost was measured here |
| Remove the fields from collection as well as scoring | Reduces collection | Breaks the existing form contract and prevents the current group analysis; goes beyond the selected policy |
| Exclude them from both models, retain separate audit-only fields and monitor groups | Removes direct scoring/reason use while preserving measurement and the form | Requires a separate model-input contract, controlled audit access and explicit review of observed group/performance costs |

## Criteria

The selected option must exclude direct scoring use in both primary and
fallback models, preserve an explainable and versioned input contract, keep
group measurement possible, and expose its performance and operational cost.
Only the measured exclusion option meets those requirements in this
experiment. Its lower scorecard AUC and adverse subgroup movements are
accepted as project tradeoffs to review and monitor, not hidden by the GBM's
higher pooled OOF AUC. Other options have no measured comparative result here.

## Decision

Adopt exclusion of `age`, `personal_status_sex` and `foreign_worker` from
scoring and reasons in **both** credit models, retaining separately labeled
audit-only fields and group reporting. The accepted project policy selects
`gbm-2026.11.1-no-sensitive` and `scorecard-2026.11.1-no-sensitive` for
conditional activation; it does not assert that they already replaced the
serving baseline.

The Model Owner implements and maintains this policy. The **AI risk and
governance lead** signs retraining approval; the **AI product owner** signs
normal release approval, under the separate RACI rows. Each must be
independent of the relevant request/implementation, or an authorized
independent substitute must be recorded. Independent retraining approval,
release approval and the member PR review are still pending.

## Consequences

- Keep `FEATURES` at twenty fields for the unchanged form; use the ordered
  seventeen-field `MODEL_FEATURES` for fitting, scoring, reasons and the loan
  book. The scorer rejects extra audit-only fields. The card still uses the
  full source rows for its unchanged group definitions.
- Store `model_inputs` and `audit_only` under a format marker inside the
  existing hashed audit JSON. Both groups affect the hash and are erased
  together by the existing mechanism. Legacy flat records remain readable
  and verifiable. This is logical separation, not independent database
  permissions; the transient gateway record still contains the full form.
- Ten tests passed, including actual seventeen-feature artifacts, 1,000-row
  direct-input invariance with positive controls, paired real-model decisions
  and unchanged form validation. Those tests mocked persistence. The separate
  [isolated runtime receipt](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json)
  now records 63/63 checks passed on eight manual applications: strict APIs,
  real PostgreSQL append/read/chain verification, correct model versions,
  seventeen-input book re-scoring and restored level 1. This bounded check
  does not establish accuracy, SLO attainment or actual baseline promotion.
- Preserve the frozen baseline, new image/artifact identities and both
  unchanged card outputs. Deploy the matching application roles together;
  an old twenty-field book needs an explicit migration or a fresh isolated
  lab. The experiment rejects old book entries before transport and does not
  implement a migration or authorize deleting them.
- Monitor the same age/status/foreign-worker groups, with sizes and outcome
  composition, including the youngest-group bad-among-approved increases
  and foreign-worker approval decreases. Further constraints or thresholds
  require their own measured decision; none is silently added here.
- [ADR 0004](0004-replace-credit-scorecard.md) records the fallback replacement
  and downstream consequences. Final runtime activation, human approvals and
  real-world suitability are not established by this document.
