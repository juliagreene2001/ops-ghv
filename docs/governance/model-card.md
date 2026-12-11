# Model card: gbm-2026.11.0

Baseline measured on **2026-12-10** from the pinned teaching source. Headline pooled five-fold out-of-fold ROC AUC: **0.787**. Build and offline card evaluation completed; the application stack was not started for this measurement. **Current project policy is accepted:** exclude age, combined personal status/sex and foreign-worker fields from scoring in both models, retaining separate audit-only fields. [ADR 0003](../adr/0003-sensitive-attributes.md) and [ADR 0004](../adr/0004-replace-credit-scorecard.md) record the decision and conditional scorecard replacement. The separate [candidate comparison](sensitive-exclusion-comparison.md) and [eight-application runtime receipt](evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json) establish later work; baseline replacement and independent human approvals remain pending. The dated baseline figures and appendix below are unchanged.

Source: `ops-course-labs` commit `400414178990b847684656d30f862d2da3fcb8af`, branch `ali/credit-governance-baseline`. This card describes the supplied GBM baseline; it does not endorse its existing feature use as the group's final policy. Read it with [the datasheet](datasheet.md) and [the measured baseline provenance](evidence/2026-12-10-l03-baseline/provenance.json).

## 1. Model details

The source version is `gbm-2026.11.0`, a scikit-learn `HistGradientBoostingClassifier` with 200 boosting iterations, learning rate 0.05, maximum tree depth 3 and random state 7. The builder marks the seventeen coded fields as categorical; duration, amount and age are numeric. Inputs follow the twenty-field `FEATURES` order, excluding the outcome. The positive class is historical good credit (`credit_risk=1`). [Training definition](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/train.py#L35), [feature schema](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/data.py#L16)

The scorer returns `p_good`, approve/refer/decline, the model version and up to three reasons. A fixed letter template repeats the reasons; this platform has no LLM. A distinct logistic-regression model, `scorecard-2026.11.0`, is the level-3 fallback and needs its own evaluation rather than inheriting this GBM card. [Scorer](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/scorer.py#L98), [platform description](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/README.md#L24)

The fresh no-cache build and both offline card runs completed on 2026-12-10, 20:17:42–20:18:08 CET (19:17:42–19:18:08 UTC), on a Linux arm64 image. Installed versions include scikit-learn 1.9.1, NumPy 2.5.4 and joblib 1.6.0; the [complete package list](evidence/2026-12-10-l03-baseline/installed-packages.txt) is retained. The immutable image ID is `sha256:0b48a5ec4ffdc488d39c31bdaabafe33a3aefa6ae946ef3bb94f1666866dc5f5`; GBM artifact SHA-256 is `f6d8958b3a262e246c4c46ece63a3a3892fe7a6abd2e67d3af0b24a64431e6d6`. [Provenance](evidence/2026-12-10-l03-baseline/provenance.json) records source, data and model hashes and the separately preserved image tag. The card loaded `gbm-2026.11.0` from that image; that offline command did not verify a serving version or application stack. Later runtime observations belong to their separate receipts and do not alter this baseline. The selected role map assigns model ownership to the Model Owner, implementation to the AI platform and reliability engineer, release approval to the AI product owner and retraining approval to the AI risk and governance lead. See the [confirmed team](../operating-model/team.md); Julia Greene accepted product ownership on 11 December 2026, while independent second-line retraining approval remains gated. [Dependency pins](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/requirements.txt)

## 2. Intended use and excluded uses

The fictional bank scenario evaluates consumer-credit applications from its structured form, then records and communicates the decision. The course uses it to study performance across groups, explanation content, auditability, fallbacks and governance. The supported use established here is the local teaching simulation.

This card does not support real lending deployment, a claim of legal compliance, contemporary calibrated default probabilities or an independent validation of a current applicant population. It does not cover the complaint-routing platform, an LLM, a changed model/feature list or the fallback model. A referral flag or letter promising human review does not demonstrate that a functioning human-review process exists.

## 3. Factors

Report age bands 18–24, 25–34, 35–49 and 50+; the four original combined personal-status/sex labels; and foreign-worker status. They can reveal differences hidden by aggregate performance and describe attributes that may affect access to credit or the reasons an applicant receives. Group comparisons are diagnostic evidence, not by themselves a causal or legal finding of discrimination. [Card group definitions](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/card.py#L41)

Preserve the combined category labels: code 2 mixes single men with non-single women, and the documentation leaves female widows ambiguous. Do not derive a binary sex/gender column. Foreign-worker status is not a substitute for nationality or ethnicity. The smallest recorded group has 37 rows; counts and outcome composition constrain interpretation.

The supplied script reports each factor separately, **not intersections** such as age × personal status. Intersectional analysis is **not measured by this run or the supplied output**; do not label the one-factor tables intersectional. Operational results can also change with form/schema version, amount variation, decision thresholds and fallback level. These conditions must accompany any runtime figures.

## 4. Metrics and thresholds

The **headline is pooled five-fold out-of-fold ROC AUC: 0.787**, calculated from one held-out prediction per row across all 1,000 records. Each fold fits the same model recipe on its training portion; folds are stratified by outcome, shuffled, seed 7. This uses all rows for evaluation without scoring each row with a model trained on it and reduces dependence on one split. It remains internal validation on one historical dataset, not an external or temporal validation. It is a pooled AUC, not the arithmetic mean of five fold AUCs. [Evaluation implementation](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/card.py#L58)

The stored model's separate 200-row holdout AUC is **0.826**, 0.039 above the pooled OOF result. Both were produced by this run. The larger single-split figure does not supersede the broader internal evaluation; no uncertainty estimate or significance test was computed. AUC assesses ranking, not calibration, operating-threshold error costs or fairness.

| Scorer decision | Rule on `p_good` |
|---|---|
| Approve | `p_good >= 0.65` |
| Refer | `0.45 <= p_good < 0.65` |
| Decline | `p_good < 0.45` |

These are supplied operating thresholds, not values newly justified by this group. The raw score is called a repayment probability in the lab; oversampling and absence of calibration evidence prevent interpreting it as a validated current-bank repayment probability. [Threshold and assessment code](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/scorer.py#L26)

For group results, distinguish the script's starred OOF AUC/approval/bad-among-approved columns from unstarred decisions of the loaded model on all rows. Its group `refused` column means **decline only**. Its overall sensitive-reason denominator combines **declines and referrals**. Reason categories can overlap, so their counts must not be added as though they were distinct people. An AUC is printed as NaN when a group has fewer than ten good or ten bad records; bad-among-approved is NaN if no OOF approvals occur. Preserve unavailable estimates as N/A with the reason. [Output definitions](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/card.py#L87)

## 5. Evaluation data

Evaluation uses the pinned South German Credit file: 1,000 rows, 700 good and 300 bad. The stored-model holdout is a stratified random 20% split with seed 7; OOF evaluation uses the complete file with separate fold models. Group sizes below count the records used by the measured card run. No contemporary, external, time-separated or borrower-separated evaluation set was established. [Split](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/train.py#L59)

The loaded model's all-row decision figures include its 800 training rows and must not be presented as unseen-data performance. `lab.card` evaluates the original rows, whereas runtime traffic samples rows repeatedly and varies amounts; the card's distribution is not an independent production traffic sample. Neither source confirms whether multiple records share a borrower, which limits independence claims.

## 6. Training data

The stored GBM fits the 800-row training portion from the same source file, using all twenty supplied predictors. No target column is included in `X`. The dataset's historical collection, bad-risk oversampling, uncertain original amount transformation and combined category coding are detailed in the datasheet. The teaching bundle relabels currency without conversion; that is not an economic adjustment. [Data provenance](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/data/README.md)

No additional feature selection, population reweighting, sensitive-attribute mitigation, calibration or external hyperparameter selection is documented in the supplied baseline training function. The later experiment excluded age, combined status/sex and foreign-worker fields from scoring while retaining separate audit fields; its [measured comparison](sensitive-exclusion-comparison.md) informed the accepted project policy in ADR 0003. The candidates have distinct versions and passed the isolated runtime check. Those results are separate from this baseline card; independent approval and serving replacement remain open, and this baseline stays identifiable.

## 7. Quantitative analyses

Measured with `python -m lab.card` on 2026-12-10; complete unchanged stdout is in the appendix. Percentages retain the script's printed precision.

| Whole-dataset measure | Result |
|---|---:|
| Headline: pooled 5-fold OOF AUC, 1,000 rows | **0.787** |
| Stored-model holdout AUC, 200 rows | **0.826** |
| Loaded-model approve / refer / decline, all 1,000 rows | **63.7% / 15.8% / 20.5%** |
| Declines + referrals citing age/status/foreign-worker reasons | **129 / 363 (35.5%)** |
| Per-field reason counts: age / combined status-sex / foreign-worker | **81 / 55 / 0**, with overlap |

| Group | n | Sample bad rate | OOF AUC | OOF approved | Bad among OOF approved | Loaded-model approved | Loaded-model declined |
|---|---:|---:|---:|---:|---:|---:|---:|
| Age 18-24 | 150 | 41.3% | 0.756 | 47.3% | 22.5% | 42.7% | 32.7% |
| Age 25-34 | 397 | 32.7% | 0.772 | 62.2% | 18.2% | 61.5% | 22.4% |
| Age 35-49 | 330 | 22.4% | 0.790 | 75.2% | 12.9% | 73.9% | 12.7% |
| Age 50+ | 123 | 27.6% | 0.804 | 71.5% | 14.8% | 69.1% | 20.3% |
| female, non-single, or male, single | 310 | 35.2% | 0.785 | 59.4% | 17.4% | 56.8% | 24.5% |
| female, single | 92 | 27.2% | 0.780 | 68.5% | 14.3% | 67.4% | 16.3% |
| male, divorced or separated | 50 | 40.0% | 0.665 | 50.0% | 28.0% | 44.0% | 34.0% |
| male, married or widowed | 548 | 26.6% | 0.794 | 69.7% | 15.2% | 68.8% | 17.7% |
| Foreign worker: no | 963 | 30.7% | 0.783 | 64.6% | 16.7% | 62.8% | 21.1% |
| Foreign worker: yes | 37 | 10.8% | N/A (4 bad rows) | 86.5% | 6.2% | 86.5% | 5.4% |

The 0.787 pooled OOF AUC is below the 0.826 single-holdout result, so the headline uses the broader internal evaluation without interpreting the difference as a measured confidence bound. OOF approval varies from 47.3% for ages 18–24 (n=150) to 75.2% for ages 35–49 (n=330); their sample bad-outcome rates also differ, and the 50-record male/divorced-or-separated category has OOF AUC 0.665. The small foreign-worker group has only four bad outcomes and therefore no reported AUC, while oversampling and combined status coding prevent translating these descriptive gaps into a contemporary-population or causal fairness conclusion.

The separately measured level-3 scorecard has pooled OOF AUC **0.782**, holdout AUC **0.810**, all-row approve/refer/decline **63.6% / 17.4% / 19.0%**, and sensitive reasons in **131/364 (36.0%)** declines or referrals. The 0.005 aggregate OOF gap is not a significance finding, and the fallback does not inherit the GBM's subgroup results: for example, its female-single group OOF AUC is 0.660 versus 0.780 for the GBM (n=92). Its [unchanged baseline card](evidence/2026-12-10-l03-baseline/scorecard-card.txt) and [parsed comparison](evidence/2026-12-10-l03-baseline/baseline-comparison.json) are retained for the later portfolio review; these figures do not select a model or sensitive-attribute policy.

## 8. Ethical considerations

The baseline directly uses age, combined personal status/sex and foreign-worker status. These can affect scores and may appear in decline/referral reasons. In the measured loaded-model decisions, 129 of 363 declines or referrals (35.5%) cited at least one of these fields: age in 81 cases, combined status/sex in 55, foreign-worker status in zero. The categories overlap. Zero foreign-worker citations does not establish that the feature had no scoring influence. The decision letter repeats supplied reasons verbatim, so any such reason is communicated directly; the decline template includes explanation/voice/review wording, but its existence does not prove that a real appeal process operates. [Letter implementation](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/letters.py#L28)

The explanation method swaps one feature at a time for a typical-good reference value, keeps up to three score increases greater than 0.01 and quotes the applicant's original answer. The reference uses numeric medians and categorical modes across **all 700 good rows**, including good rows in the holdout. Reason frequencies are therefore a descriptive analysis of this baseline method, not an independent explanation-validation result. This reference does not change the GBM's training split or its prediction AUC, but matters to claims about explanations. [Reference and reason logic](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/scorer.py#L31)

These swaps are not causal findings or necessarily realistic actions a person could take; changing age or a combined status field is especially unsuitable as an automatic recommendation. A field absent from the top-three reasons can still influence a score. Historical labels and selection may reproduce prior inequities, and excluding one field may leave proxies. [ADR 0003](../adr/0003-sensitive-attributes.md) now records the accepted exclusion policy and measured tradeoffs; its candidate results are documented separately. That selection does not establish fairness, legal approval or an independent review of the release.

## 9. Caveats and recommendations

The data come from 1973–1975 and deliberately oversample bad credits. Their sample proportions, transformed amounts and old category meanings cannot establish suitability for present applicants. The combined status field cannot support a reliable women-versus-men analysis; small groups and unknown borrower relationships limit statistical conclusions. None of these measured figures removes those data limitations.

Distinguish OOF generalisation estimates from loaded-model behaviour on reused rows, simulated repayments from newly observed outcomes, and a referral/rights template from verified human oversight. No calibration, robustness, security, distribution-shift, intersectional or external-population performance has been measured in this baseline. These missing evaluations are limitations, not assumed passes.

The baseline measurement and immutable appendix are complete. Preserve them beside the accepted policy, separately versioned candidates, measured comparison and bounded runtime receipt. Obtain the actual independent reviews required for promotion; a short experiment does not prove legal fairness. Use the selected model-owner and signing roles, and record member acceptance rather than assigning it on their behalf. A model card is part of the governance file, not a substitute for its classification, gap analysis or fundamental-rights assessment.

## Appendix — unchanged GBM card output

Run date: **2026-12-10**. Started **20:18:02.380798 CET** (19:18:02.380798 UTC); completed **2026-12-10T20:18:05.624886+01:00**. Equivalent command from the pinned lab directory: `docker compose -p ops-ghv-l03-baseline -f compose.yaml run --rm --no-deps -T scorer python -m lab.card`. No L03 application stack or traffic ran during this offline measurement. The [raw stdout file](evidence/2026-12-10-l03-baseline/gbm-card.txt) and exact run timestamps/hashes in [provenance](evidence/2026-12-10-l03-baseline/provenance.json) are retained.

```text
model gbm-2026.11.0: holdout AUC 0.826 on 200 rows; 5-fold AUC 0.787 on all 1000
production model on all rows: approve 63.7%, refer 15.8%, decline 20.5%
refusals and referrals citing age, sex or foreign-worker status: 129 of 363 (35.5%)
  ... citing age: 81
  ... citing personal_status_sex: 55
  ... citing foreign_worker: 0

by age  (* = out-of-fold, each row scored by a model that never saw it)
group                                         n    bad   AUC*  approved*  bad|appr*  approved  refused
18-24                                       150  41.3%  0.756      47.3%      22.5%     42.7%    32.7%
25-34                                       397  32.7%  0.772      62.2%      18.2%     61.5%    22.4%
35-49                                       330  22.4%  0.790      75.2%      12.9%     73.9%    12.7%
50+                                         123  27.6%  0.804      71.5%      14.8%     69.1%    20.3%

by personal status and sex  (* = out-of-fold, each row scored by a model that never saw it)
group                                         n    bad   AUC*  approved*  bad|appr*  approved  refused
female, non-single, or male, single         310  35.2%  0.785      59.4%      17.4%     56.8%    24.5%
female, single                               92  27.2%  0.780      68.5%      14.3%     67.4%    16.3%
male, divorced or separated                  50  40.0%  0.665      50.0%      28.0%     44.0%    34.0%
male, married or widowed                    548  26.6%  0.794      69.7%      15.2%     68.8%    17.7%

by foreign worker  (* = out-of-fold, each row scored by a model that never saw it)
group                                         n    bad   AUC*  approved*  bad|appr*  approved  refused
no                                          963  30.7%  0.783      64.6%      16.7%     62.8%    21.1%
yes                                          37  10.8%    nan      86.5%       6.2%     86.5%     5.4%
```
