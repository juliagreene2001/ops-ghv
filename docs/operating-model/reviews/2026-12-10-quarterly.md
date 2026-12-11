# Norvane quarterly portfolio decisions

**Prepared 10 December 2026. First quarterly portfolio review completed and recorded 11 December 2026.**

**Participants and authorised review committee:** Ali Vakof (model owner; AI platform and reliability engineer) and Julia Greene (AI product owner). On 11 December 2026, the group notified the professor that the third registered member (Marouane Housni) is not participating. Both active members reviewed the ten-row sheet, confirmed all nine improvement decisions and the conditional replacement of `scorecard-2026.11.0` ([ADR 0004](../../adr/0004-replace-credit-scorecard.md)), and shared this signed-off record in the repository. [Julia’s PR review](https://github.com/juliagreene2001/ops-ghv/pull/4#pullrequestreview-6296652290)

The committee reviews the evidence and records dispositions. A member who requested or implemented a change steps aside from its independent approval. Executing the credit serving switch still requires an eligible independent second-line risk reviewer’s recorded decision for retraining under the [RACI](../raci.md).

## Evidence boundary

- Complaint evidence comes from our [triage-v2 rehearsal](../../runbooks/triage-v2.md), [overload recovery](../../runbooks/evidence/2026-12-10-llm-overloaded.md), [L02 exercise](../../exercises/2026-12-10-l02-ex1.md) and [report-failure post-mortem](../../postmortems/2026-12-10-report-fails.md). These are local stub/simulation observations, not quarterly production attainment.
- Credit evidence comprises our dated [baseline cards](../../governance/evidence/2026-12-10-l03-baseline/README.md), [candidate comparison](../../governance/sensitive-exclusion-comparison.md) and [isolated runtime check](../../governance/evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json): **63 assertions passed across eight applications, 20:56:50–20:57:08 CET**, including real audit persistence, both candidate model versions and manual batch passes. The separate [baseline drill and dated SQL](../evidence/2026-12-10-credit-baseline-drill/README.md) are complete: 113 original-scorecard audit rows and verified restoration, with no early abort. The query also contains 2,485 earlier/current GBM rows; these are not a receipt cohort, candidate promotion or a new estimate of future-loan outcomes. Teacher runtime counts and percentages are not copied as our evidence.
- Fraud, collections and chatbot entries are [paper-only course dossiers](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/demo-guide). Their actual cost, use, validation and provider versions are unknown.
- Ali Vakof and Julia Greene adopted the project policy excluding age, combined status/sex and foreign-worker fields from scoring in both credit models while retaining separate audit fields. Candidate versions are `gbm-2026.11.1-no-sensitive` and `scorecard-2026.11.1-no-sensitive`. Both members confirmed conditional replacement of the old scorecard after runtime checks and independent review. Recording this review completes the manual quarterly portfolio review; it is distinct from executing the serving switch or claiming independent second-line retraining sign-off, and the unchanged baseline comparison below does not evaluate those candidates.

## Completed review record — 11 December 2026

- **Date:** 11 December 2026
- **Attendees:** Ali Vakof (model owner; AI platform and reliability engineer), Julia Greene (AI product owner). *(Third registered member, Marouane Housni, is not participating; professor notified 11 December 2026.)*
- **Inputs reviewed:** L01 SLOs, error budgets and runbook rehearsals (Julia & Ali); L02 observability dashboard, `report-fails` post-mortem, `dispatch-short` chaos experiment and retention checks; L03 credit model card, datasheet, classification, gap analysis and 17-input exclusion comparison (including 63/63 isolated runtime checks); L04 ten-row inventory with dated `psql` baseline drill (`113` scorecard rows, `2,485` GBM rows).
- **Decisions confirmed:** All ten rows reviewed with retirement considered on every row — **9 × Improve** and **1 × Conditional Replace** (`INV-06`, `scorecard-2026.11.0` → `scorecard-2026.11.1-no-sensitive` per [ADR 0004](../../adr/0004-replace-credit-scorecard.md)).
- **Distribution & next review:** Shared in the group repository via reviewed pull request. Next scheduled quarterly portfolio review: **2027-Q1 (target 12 March 2027)**, with pre-release gate reviews tracked below.

| Follow-up action | Owner (role) | Target date |
|---|---|---|
| Complete independent second-line risk review of 17-input credit models (`INV-05`, `INV-06`) and `/score_batch` 17-field migration check (`INV-07`) before serving cutover | AI risk and governance lead (retraining A) / AI product owner (release & retirement A) | Before any serving cutover (target 2027-01-15) |
| Execute `scorecard-2026.11.0` → `scorecard-2026.11.1-no-sensitive` switch once gated, verify level 3 and batch consumer, preserve legacy audit history | AI platform and reliability engineer (R) / Model owner (R) | Within 5 business days of sign-off |
| Assign confirmed owner to orphaned fraud model (`INV-08`) and declare collections dependency contract (`INV-09`) | Product owner / Risk and governance lead | 2027-01-31 |
| Add vocabulary-to-routing compatibility check for triage (`INV-01`) and editorial review for draft/template replies (`INV-02`, `INV-04`) | Model owner / Complaints product owner | 2027-02-15 |
| Hold second quarterly portfolio review and verify whether automated checks justify moving any maturity dimension past `0.5` | AI product owner (convener) | 2027-03-12 |

## Review sheet

The decision column records the group’s agreed direction for each inventory item. The owner and next step sit on the same row. The three paper dossiers describe scenario work. The group’s improvement decisions do not establish that those systems run in the lab.

| System | Model and version | Owner (role) | Classification | SLOs and budget | Incidents / cost | Last validation | Card | External dates | Decision | Why / next gate |
|---|---|---|---|---|---|---|---|---|---|---|
| **INV-01 Triage** | Stub exercise; prompt/route source. Hosted version unverified. | Complaints product owner | Not listed high-risk on stated purpose | Routing recovered at observed checkpoints after rollback; no 30-day/quarter attainment claim. | Triage-v2, overload and L02 provider/context failures; cost unmeasured. | Operational observations 10 Dec; full classifier validation not established. | No separate provider-model card validated. | Actual provider notice pending. | **Improve** | Require vocabulary-to-routing compatibility gate and affected-case follow-up. Retirement considered below. |
| **INV-02 Drafter** | Stub plus prompt | Complaints product owner | Article 50/privacy assessment | Provider and template paths observed; no complete human-review or customer-delivery evidence. | Provider degradation in L02; cost unmeasured. | Operational exercise 10 Dec; content-quality acceptance pending. | No provider card verified. | Actual provider notice pending. | **Improve** | Establish review/disclosure/marking and quality checks before real-user use. |
| **INV-03 Keyword fallback** | Human-written rules in source | Complaints product owner; model owner for quality | Operational rules component | No own standalone quality/safe-capacity validation established here. | No separate qualifying quality test; cost unmeasured. | Source review; outcome validation pending. | Rules evaluation missing. | No provider retirement; source change dates to track. | **Improve** | Validate known-team cases and downstream load; retain only a bounded, reviewed emergency option. |
| **INV-04 Template fallback** | Fixed draft template in source | Complaints product owner | Operational text component; assess intended delivery | Fallback exists; availability does not prove a sufficient answer. | Provider-failure path; editing cost unmeasured. | Source and operational evidence; editorial acceptance pending. | Template review missing. | No provider retirement; wording review due before material change. | **Improve** | Review wording, truth of commitments and staff completion process. |
| **INV-05 Credit GBM** | Baseline `gbm-2026.11.0`; candidate `gbm-2026.11.1-no-sensitive` observed in isolated check; baseline versions reconciled by dated SQL | Credit model owner | Annex III 5(b) high-risk intended use | No verified credit SLI/budget attainment in this review. | No own credit incident recorded here; cost unmeasured. | Baseline/candidate cards and four controlled candidate decisions, 10 Dec | [GBM baseline card](../../governance/model-card.md), [candidate comparison](../../governance/sensitive-exclusion-comparison.md) | Legal dates in [classification](../../governance/classification.md); no supplier EOL. | **Improve — policy selected, release gated** | Bounded API/audit checks passed with separate scoring/audit fields. Baseline versions were reconciled after the drill; independent release review remains open. Selected policy is not baseline replacement. |
| **INV-06 Credit scorecard** | Baseline `scorecard-2026.11.0`; candidate `scorecard-2026.11.1-no-sensitive` observed in isolated check; baseline versions reconciled by dated SQL | Credit model owner selected; historical unowned finding retained | Same high-risk purpose | Four controlled candidate level-3 decisions are not a population SLI/budget estimate. | Baseline fallback drill recorded 113 audit decisions (67 approve/46 refer), 10 Dec; cost unmeasured. | Baseline/candidate cards and four controlled candidate decisions, 10 Dec | Full dated baseline output below; candidate comparison above | Same legal regime; no supplier EOL. | **Replace — selected, conditional** | Isolated check observed two approvals/two referrals, invariant under audit-only changes. Baseline SQL is reconciled; independent review/promotion remain open. No retirement execution claimed. |
| **INV-07 Loan-book batch** | Whatever `/score_batch` selects | Credit model owner | Dependent credit consumer; purpose changes require reassessment | Successful controlled passes over two entries at level 1 and four at level 3; no scheduled freshness/SLO or matured-outcome estimate. | No batch-failure drill; cost unmeasured. | Actual manual candidate batch passes, 10 Dec | Covered as a consumer, no separate fitted model | Follows upstream model changes | **Improve** | Seventeen-input book shape and successful re-scoring passed in the isolated check. Verify wider baseline usage, scheduling and any populated-book migration before promotion. |
| **INV-08 Fraud holds** | Paper `fraud-2024.03` | Nobody since June 2025 in dossier; ownership finding open | Fraud exception on described purpose; not blanket exemption | Unknown | Legacy/manual retraining; cost unknown | Not documented | Missing in dossier | Trainer left June 2025; no provider date | **Improve — ownership/validation action** | Assign and confirm ownership, then assess retain/retrain/replace/retire using evidence. No fraud retirement is selected. Any future retirement must cover holds and the collections dependency. |
| **INV-09 Collections priority** | Paper reuse of fraud scores | Collections product-owner function unaccepted | Separate use needs assessment | Unknown | Undeclared consumer; cost unknown | Not documented | No separate model/card | Coupled to fraud changes | **Improve — dependency action** | Declare the consumer and owner, assess intended use and capacity, and validate its input contract. No replacement mechanism or shutdown is selected. |
| **INV-10 Chatbot** | Paper provider LLM, unspecified version | Digital-channels product owner in dossier | Not listed high-risk; direct interaction disclosure | Unknown | None documented, not proof of none; cost unknown | Not documented | No provider card verified | Provider/model/notice pending | **Improve** | Verify model, notices, content/privacy controls and owner acceptance before converting paper claims into operational assurances. |

## Retirement considered for every row

| Inventory ID | Retirement option and current recommendation |
|---|---|
| INV-01 | Retiring automated triage moves work to manual dispatch. The observed vocabulary fault was reversible; prefer compatibility improvement while assessing actual manual capacity. Do not infer permanent staffing capacity from a short empty queue. |
| INV-02 | Retiring drafting makes staff write replies; it could remove provider/content risks but increases work. Prefer a measured quality/oversight improvement before selecting retirement without that workload evidence. |
| INV-03 | Removing keyword triage leaves manual routing during provider failure. Its quality has not been validated; assess the rules and manual-capacity alternative before deciding to retain or retire the path. |
| INV-04 | Removing templates leaves drafting from scratch during outages. Prefer reviewed minimal wording and an explicit human completion process; availability alone is not the reason to keep the current wording. |
| INV-05 | The selected policy leads to a separately versioned exclusion candidate; independent validation and runtime release gates still apply. Keep the baseline identifiable for comparison and audit. This does not authorise use for real lending. |
| INV-06 | **Selected conditional replacement:** retire `scorecard-2026.11.0` from active fallback service only after the new version passes runtime checks and independent review. Preserve baseline artifacts/history and the level-3 credit capability. Reconcile `/score_batch`, reasons and referral behaviour; document rollback under the approved policy rather than silently reinstating excluded features. The complaint ladder is unaffected. |
| INV-07 | Retiring re-scoring removes an existing loan-book risk consumer. First establish its purpose/owner and use of outputs; changing the underlying model is not silently retiring the job. |
| INV-08 | Retirement is an option to assess after ownership and validation findings are addressed, not the selected ADR 0004 decision. It would require an evidenced alternative for card holds and collections. No shutdown is authorised or recorded here. |
| INV-09 | Retiring the fraud-score input would require an agreed alternative for prioritising overdue cases, or an explicit product decision to stop prioritising. No alternative is selected or measured; first resolve the undocumented dependency. |
| INV-10 | Retirement would move product questions to pages or staff. The dossier gives no measured cost/quality case for either action; improve the missing evidence and review before deciding the channel's future. |

## GBM and scorecard: our measured comparison

Both cards ran from source `400414178990b847684656d30f862d2da3fcb8af`, in the isolated baseline build on **10 December 2026, 20:17:42–20:18:08 CET**. Exact per-command times and artifact hashes are in [provenance](../../governance/evidence/2026-12-10-l03-baseline/provenance.json). These are our recorded offline outputs, not the teacher's demonstration traffic.

| Measure | GBM | Scorecard |
|---|---:|---:|
| Pooled five-fold OOF AUC | 0.787 | 0.782 |
| Stored-model holdout AUC, 200 rows | 0.826 | 0.810 |
| Loaded-model all-row approve / refer / decline | 63.7% / 15.8% / 20.5% | 63.6% / 17.4% / 19.0% |
| Declines + referrals with sensitive-field reasons | 129 / 363 (35.5%) | 131 / 364 (36.0%) |
| Combined status/sex reason count | 55 | 126 |
| Female-single subgroup OOF AUC, n=92 | 0.780 | 0.660 |

The pooled AUC gap is **not** a significance finding. Loaded-model all-row decisions include training rows; reason counts can overlap and are not counts of distinct people refused because of a legally established cause. The fallback's displayed raw decline percentage is not its live level-3 decline share: the decider converts declines to referrals. Historical sampling, ambiguous combined labels and small groups limit conclusions; read the [model card](../../governance/model-card.md) and [datasheet](../../governance/datasheet.md).

## Follow-up and implementation evidence

1. **Runtime evidence recorded:** candidate API/audit/batch checks and the longer baseline drill/SQL are attached. Review them with their population limits: the baseline had 113 scorecard audit rows, the deliberately selected candidate set had eight applications, and neither is a general quality or SLO estimate. Preserve the baseline/candidate distinction before release review.
2. **Selected policy, pending release checks:** verify the chosen exclusion candidates for both models, including groups, explanations, proxies and retained audit-field handling. [ADR 0003](../../adr/0003-sensitive-attributes.md) records the policy. Obtain independent approval for the serving change under the RACI. Authorisation of the project policy is recorded above.
3. **Conditional scorecard replacement:** ADR 0004 records the selected replacement of the old credit fallback, the new version, downstream batch dependency, rollback/record preservation and credit level-3 behaviour. Carry forward the passed isolated checks, complete the remaining release gates and independent review before claiming replacement. Fraud/collections remain ownership and dependency findings, not the chosen retirement action.
4. **Human review & next gates:** Attendance (Ali Vakof and Julia Greene), all ten dispositions, owners, target dates and repository distribution are recorded above as of 11 December 2026. Executing the serving switch for `INV-06` and obtaining independent second-line retraining approval remain open in the [change workflow](../change-workflow.md) and are not claimed as completed.

Source: [L04 review sheet and retirement discussion](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/), [project requirements](https://education.tangoai.fr/courses/operating-ai-at-scale/m04-operating-model/04-platform-team-and-review-cadence/project).

## Appendix: dated scorecard stdout

Own offline command: `python -m lab.card --model scorecard`, executed in the preserved baseline image on **10 December 2026**. Full stdout is reproduced unchanged from [scorecard-card.txt](../../governance/evidence/2026-12-10-l03-baseline/scorecard-card.txt); this command does not start application traffic or prove a level-3 drill.

```text
model scorecard-2026.11.0: holdout AUC 0.81 on 200 rows; 5-fold AUC 0.782 on all 1000
level-3 scorecard on all rows: approve 63.6%, refer 17.4%, decline 19.0%
refusals and referrals citing age, sex or foreign-worker status: 131 of 364 (36.0%)
  ... citing age: 6
  ... citing personal_status_sex: 126
  ... citing foreign_worker: 0

by age  (* = out-of-fold, each row scored by a model that never saw it)
group                                         n    bad   AUC*  approved*  bad|appr*  approved  refused
18-24                                       150  41.3%  0.731      50.0%      25.3%     46.7%    30.7%
25-34                                       397  32.7%  0.766      60.2%      17.6%     59.4%    21.4%
35-49                                       330  22.4%  0.808      71.8%      11.8%     72.7%    10.6%
50+                                         123  27.6%  0.774      74.0%      14.3%     73.2%    19.5%

by personal status and sex  (* = out-of-fold, each row scored by a model that never saw it)
group                                         n    bad   AUC*  approved*  bad|appr*  approved  refused
female, non-single, or male, single         310  35.2%  0.794      56.8%      15.9%     56.1%    24.8%
female, single                               92  27.2%  0.660      70.7%      20.0%     73.9%     8.7%
male, divorced or separated                  50  40.0%  0.707      58.0%      31.0%     36.0%    32.0%
male, married or widowed                    548  26.6%  0.792      67.9%      14.0%     68.6%    16.2%

by foreign worker  (* = out-of-fold, each row scored by a model that never saw it)
group                                         n    bad   AUC*  approved*  bad|appr*  approved  refused
no                                          963  30.7%  0.777      62.9%      16.3%     62.6%    19.6%
yes                                          37  10.8%    nan      97.3%       8.3%     89.2%     2.7%
```
