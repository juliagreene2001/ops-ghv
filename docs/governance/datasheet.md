# Datasheet: South German Credit

Dataset/source facts checked on **2026-12-10**, with the bundled file hashes preserved alongside the measured baseline. The [selected role map](../operating-model/team.md) assigns responsibility; member acceptance and group review remain pending. Dataset counts below describe the pinned file; they are not model-performance measures. [ADR 0003](../adr/0003-sensitive-attributes.md) separately records the accepted project policy: exclude age, combined personal status/sex and foreign-worker fields from scoring while retaining audit-only fields. That policy does not change the original dataset facts documented here.

Dataset citation: **South German Credit [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5QG88.** The official record was checked for this work and is also recorded in [the source-check note](evidence/2026-12-10-l03-baseline/uci-source-check-2026-12-10.md). The teaching copy is pinned to `ops-course-labs` commit `400414178990b847684656d30f862d2da3fcb8af`.

## 1. Motivation

The public release corrects coding information in the older Statlog German Credit dataset and adds background, drawing on the Open Data LMU representation and other German-language sources. It was donated to UCI on 19 June 2020. In this course, it supports a reproducible credit-model example and examination of decisions, explanations and governance. [UCI record](https://archive.ics.uci.edu/dataset/573/south%2Bgerman%2Bcredit), [teaching provenance](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/data/README.md#L13)

The original bank's purpose for assembling this particular research sample, original collecting institution/person, funding arrangements and approval process are **not documented in the sources reviewed here**. Knowing them would clarify selection incentives, responsibility for the original labels and whether later uses are consistent with the collection context. A repository citation or a paper referenced by UCI does not establish those facts.

## 2. Composition

The bundled table has 1,000 records, twenty predictors and one binary outcome. Static inspection confirmed 700 records labelled good (`kredit=1`) and 300 bad (`kredit=0`), with consistent row lengths. UCI's page headline says 21 features, while its description says twenty predictors; the bundled twenty-plus-target schema resolves the counting distinction. UCI reports no missing values. [Schema and target mapping](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/data.py#L16), [dataset counts and file hashes](evidence/2026-12-10-l03-baseline/provenance.json)

The predictors cover account status, duration, credit history, purpose, amount, savings, employment duration, instalment burden, combined personal status/sex, other debtors, residence duration, property, age, other instalment plans, housing, number of credits, job, dependants, telephone and foreign-worker status. In the lab, duration, amount and age are numeric; the remaining seventeen fields use the supplied codes. Some coded variables are ordinal in the source, but the model builder treats all coded fields as categorical. [Code table](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/data/codetable.txt), [model encoding](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/train.py#L38)

| Recorded grouping | Observed counts in the pinned file | Interpretation limit |
|---|---:|---|
| Age bands 18–24 / 25–34 / 35–49 / 50+ | 150 / 397 / 330 / 123 | Observed ages are 19–75. Band labels do not imply that every age in a band is represented. |
| Combined personal-status/sex codes 1 / 2 / 3 / 4 | 50 / 310 / 548 / 92 | Report codes with their exact labels; do not turn them into a binary sex or gender variable. |
| Foreign-worker code 1 / code 2 | 37 / 963 | The code table labels these yes/no. The small group limits precision; it is not a nationality or ethnicity label. |

Code 2 combines single men and non-single women; the coding also leaves female widows ambiguous. Sex cannot reliably be reconstructed, and the variable does not measure gender identity. [Documented coding limitation](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/data/README.md#L21)

These are financial records with demographic and potentially sensitive attributes. No names or addresses appear among the twenty-one columns inspected, but that is not proof of irreversible anonymisation or permission to link rows to people. Duplicate borrowers, repeated contracts, links between records and completeness of the original population are **not documented**. Knowing them would affect independence assumptions, splitting strategy and privacy assessment.

## 3. Collection process

The source describes actual credits from 1973–1975, selected through stratified sampling with bad outcomes deliberately overrepresented. The 30% bad-outcome share therefore describes this sample, not the prevalence in a current lender's portfolio. [Teaching provenance](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/data/README.md#L17)

The original sampling frame, stratum probabilities/weights, precise geographic and institutional coverage, collection instruments, rejected-applicant coverage, borrower notice/consent and ethics review are **not documented in the reviewed sources**. The dataset name alone does not establish those details. These omissions matter: sampling weights affect prevalence estimates; rejected-applicant coverage affects selection bias; borrower identities affect split independence; collection permissions affect the basis for reuse.

The source describes credit-contract compliance rather than a complete population of loan requests. We cannot assume refused applicants have observable outcomes in this table or that the historical decisions causing someone to enter the dataset were unbiased. Modern applicability needs evidence beyond a random split of these records.

## 4. Preprocessing, cleaning and labelling

The supplied README states that `SouthGermanCredit.asc` and `codetable.txt` are unchanged UCI files, downloaded on 5 November 2026. The loader maps German column names to English names and parses whitespace-separated integers. Its declared input list excludes the target `credit_risk`. No imputation, scaling or balancing is performed by that loader. [Loader](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/data.py#L122)

Amounts represent transformed Deutsche Mark values; the original amounts and transformation are unknown. The simulation relabels DM as EUR without conversion, varies the amount around each sampled row and clamps it to its configured limits. It renders coded values as form labels. These teaching transformations do not create a contemporary euro-credit dataset, and the class label is retained after changing the amount without observing a new real loan outcome. [Data transformations](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/lab/data.py#L135), [currency caveat](https://github.com/TangoAI-AlbertSchool-Data-Eng-Cloud/ops-course-labs/blob/400414178990b847684656d30f862d2da3fcb8af/l03-governance/data/README.md#L26)

The good/bad code refers to compliance with the historical credit contract. Exact default criteria, observation horizon, original adjudicators, disagreements, corrections and error rates are **not documented in the reviewed sources**. Knowing them would change what the target means, whether it is comparable across records and which mistakes a model is being asked to reproduce.

The lab's training split and model-specific encodings belong in the model card; they are not original dataset collection steps. The simulator samples existing rows, so repeated simulated applications are not independent new historical observations.

## 5. Uses

For this project, the dataset supports an offline educational comparison of the baseline GBM, its scorecard fallback, group outcomes and explanation behaviour. Preserve the code table and target polarity when reusing it. Treat approval and bad-among-approved rates as sample-conditional results, and report subgroup sizes and unavailable estimates.

The evidence does not support using this dataset/model alone to make real contemporary lending decisions, calibrate current repayment probabilities, estimate population default rates, identify individuals or claim a clean comparison between women and men. These dataset limitations still apply after the accepted scoring-feature policy. See [ADR 0003](../adr/0003-sensitive-attributes.md), the [candidate comparison](sensitive-exclusion-comparison.md) and [isolated runtime check](evidence/2026-12-10-sensitive-exclusion/runtime-receipt.json) for the later implementation and its limits; those checks do not create a contemporary dataset or supply independent release approval.

Other downstream users, previous deployments and a complete inventory of earlier uses are **not documented here**. That history would help identify known failure modes and how apparently comparable benchmarks differ. Removing an explicit attribute would not by itself establish the absence of proxies or unfair outcomes.

## 6. Distribution

UCI distributes the data and code table under **CC BY 4.0**; retain the dataset citation and identify changes. The course bundles its teaching copy. Public availability and licence permission do not establish suitability for a particular lending use. [UCI record and licence](https://archive.ics.uci.edu/dataset/573/south%2Bgerman%2Bcredit)

The reproducible identity used here is the pinned repository commit plus file checksums; no separate dataset release tag was established:

| File | SHA-256 |
|---|---|
| `SouthGermanCredit.asc` | `921fdae321892628147363b74d675d0f9b2fc940e8989064a771b693622313b6` |
| `codetable.txt` | `bb9bab3f2622e0144d323d5a70699fd794d1470ec5d998987f51f7da52679efc` |

The hashes identify this local copy; a fresh independent byte-for-byte comparison with a new UCI download was not performed for this baseline. The metadata/source check and static manifest are separate evidence. Do not mix the corrected South German coding with the older Statlog coding.

## 7. Maintenance

An update schedule, named dataset maintenance owner, guaranteed correction channel, retention/deletion process for original records and mechanism for subject requests are **not documented in the reviewed sources**. Knowing them would determine how users receive corrections, how reproducibility is preserved and how concerns about original records can be addressed. The UCI record's existence is not a maintenance-service guarantee.

For the coursework copy, retain the pinned source identity, citation and a change log; document any later import or transformation and re-evaluate affected results. The selected Model Owner role is responsible for reviewing dataset corrections, supported by the AI platform and reliability engineer; member acceptance and actual reviews remain to be recorded. This suggested documentation practice does not assert that a maintenance process is already operating.

This datasheet's outstanding source facts should remain explicitly undocumented unless new evidence resolves them. The model card and ADR must carry forward the sampling, age, combined-code, transformed-amount and historical-population limitations.
