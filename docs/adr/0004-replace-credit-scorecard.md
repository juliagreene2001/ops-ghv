# 0004: Replace the old credit scorecard with the measured exclusion variant after release gates

- **Status:** accepted
- **Date:** 2026-12-10
- **Author:** Ali Vakof, Model Owner
- **Lesson:** L04

## Context

The credit platform's level-3 scorecard makes credit decisions and also
serves nightly re-scoring when that level is active. It therefore needs an
owner, measured evidence and a release decision. The [selected role map](../operating-model/team.md)
assigns its quality to the Model Owner; fallback use does not exempt it from
the policy accepted in [ADR 0003](0003-sensitive-attributes.md).

The measured baseline `scorecard-2026.11.0` has pooled five-fold OOF AUC
0.782, holdout AUC 0.810 and sensitive-field reasons in 131/364 declines or
referrals. The measured replacement `scorecard-2026.11.1-no-sensitive` has
OOF AUC **0.776 (−0.006)**, holdout AUC **0.800 (−0.010)** and sensitive-field
reasons in **0/358**. Loaded-model all-row approval/referral/decline changes
from 63.6%/17.4%/19.0% to 64.2%/17.2%/18.6%; these reused-row figures are not
unseen-data evaluation.

Costs differ by group. Youngest-group OOF approval changes 50.0%→49.3%
and bad among approved 25.3%→28.4%. For the 37-record foreign-worker group,
OOF approval changes 97.3%→67.6%, with AUC unavailable because only four
records have bad outcomes. Female-single OOF AUC changes 0.660→0.683,
while its OOF approval and bad-among-approved remain 70.7% and 20.0%.
[All group results and exact evidence](../governance/sensitive-exclusion-comparison.md)
are retained. These differences have no reported confidence intervals and
do not establish universal fairness improvement.

The replacement and GBM candidate were fitted offline on 2026-12-10,
20:44:49–20:45:15 CET; no serving switch occurred during that measurement.
The original baseline remains available for the dated L04 inventory drill.
Its observed runtime and query results must be recorded separately from
this accepted future replacement decision.

## Options considered

| Option | For | Against |
|---|---|---|
| Keep `scorecard-2026.11.0` | Known baseline, OOF AUC 0.782 | Continues direct use of fields excluded by the accepted policy |
| Retrain on the same twenty inputs | Retains the current input contract | Does not implement the chosen policy; no measured evidence that repeating that recipe fixes the concern |
| Retire level 3 without replacement | Removes the old scorecard | Removes automated fallback decisions when the primary model is unavailable; human-review capacity is not established |
| Replace it with the measured seventeen-input scorecard | Preserves a measured automated fallback aligned with the policy | Accepts a 0.006 OOF AUC decrease and the subgroup tradeoffs; requires versioned rollout, book compatibility and review |

## Criteria

Keep a separately measured credit fallback, enforce the accepted input
policy in both models, preserve audit history and make downstream migration
explicit. The measured replacement meets these criteria with known costs.
Keeping or retraining the old input policy fails the exclusion requirement;
retirement without a replacement sacrifices fallback automation without a
staffed human alternative. Replacing the scorecard does not make it an
independent infrastructure fallback: it still shares the scorer service and
platform dependencies with the primary model.

## Decision

Replace `scorecard-2026.11.0` as the selected credit level-3 fallback with
`scorecard-2026.11.1-no-sensitive` after the runtime and independent release
gates pass. Retain the old image, model identity and audit evidence for
reproduction and controlled rollback decisions; artifact preservation is
not permission to silently use the old model as the approved fallback.

Follow the RACI's **retraining** row for model approval: the AI risk and
governance lead is accountable and the Model Owner performs the work.
Follow its **normal deployment/release** row for switching the serving
image: the AI product owner is accountable and the AI platform and reliability
engineer performs the change. For **Retirement**, the AI product owner is accountable for retiring
`scorecard-2026.11.0`. The model owner checks dependencies and model quality.
The platform engineer switches off the old serving version, checks level 3
and the batch consumer, and preserves the audit history. Consult risk and
governance before switch-off. [RACI responsibilities](../operating-model/raci.md#the-five-processes)
The signing roles are the **AI risk and governance lead** and the **AI product
owner** for their respective gates; actual independent signatures/member
reviews are pending, not supplied by this ADR.

## Consequences

- Credit level 3 remains, but its selected model version changes after
  activation. Level 3 still promotes model declines to referrals before
  audit/letter release; raw card decline rates must not be confused with
  that runtime decision distribution. The complaint platform's unrelated
  level-3 keyword router is unchanged.
- Nightly re-scoring uses the active credit model, so it must run the same
  reviewed variant image and consume seventeen-field book entries. A legacy
  full-field book is rejected before transport. No in-place book migration
  or deletion is claimed; settle that compatibility step before replacing
  an existing populated runtime.
- Update all five Python roles together and verify the serving image and
  both model versions. Preserve the twenty-field form and the separately
  labeled audit-only fields. Existing legacy audit hashes are not rewritten.
- The separate [candidate runtime receipt](../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json)
  passed 63/63 application, strict-API, real audit append/read/verify, model
  version and seventeen-input book checks on eight manual applications.
  Obtain independent human approvals and verify the actual serving switch
  before declaring the old fallback retired. The baseline remains unchanged;
  the bounded candidate check is not an accuracy or SLO estimate.
- If no reviewed automated fallback is usable, credit level 4 marks work
  for manual review; it does not create staff or prove a human decision
  happened. Escalate that capacity/recovery decision explicitly. Do not
  restore an unavailable primary merely because a timer expired.
- The [credit-specific degradation section](../degradation.md#credit-platform--separate-selected-hierarchy)
  records the target hierarchy and current activation boundary. This ADR is
  the accepted replacement decision, not a claim that the serving switch or
  a successful level-3 drill has already happened.
